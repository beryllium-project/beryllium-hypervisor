(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the lifecycle model's progress, for the obligation "no wait
 * on a guest" (planning/mvp-m18-design.md, 4.12). From every state that
 * a run reaches, the harts' own steps alone, with no guest's step and no
 * failure label (hrun), reach a quiet state or a failed boot
 * (reach_quiet): every ring empty, but a shut-down hart's inbound
 * leftovers; every hart at rest; nothing in flight at hart 0. The
 * argument: a measure, a sum over the VS domains of a weight for each
 * hart's phase, each record in its rings, and each decided restart whose
 * RESTART is still to be posted; each of the harts' steps that the
 * argument takes lowers it or fails the boot; and in each live state that
 * a run reaches and that is not quiet, such a step is enabled
 * (progress_step), by the invariant: what a waiting hart waits for is on
 * its way.
 * Bound: the model has no clock, so how long a wait lasts is not stated:
 * the waits' bounds rest on 4.10 and the measurements. A crossing that
 * 4.4 keeps fails the boot, and a failed boot takes no step.
 * Imports: the standard library alone, and the lifecycle modules.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import LifecycleModel LifecycleFacts LifecycleInvariant.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* A quiet state                                                       *)
(* ------------------------------------------------------------------ *)

(* The phases at rest: the guest runs; paused, terminated, or shut
   down. *)
Definition rests (p : phase) : bool :=
  match p with PVS | PPaused | PTerm | PStop => true | _ => false end.

(* Nothing in flight at hart 0 for a VS domain: no request pending on
   it, no answer awaited, no notice to it, no RESTART to post, not
   restarting. *)
Definition no_flight (k : track) : bool :=
  negb (involved k) && negb (t_post k) &&
  negb (cphase_eqb (t_ph k) CRestarting).

(* Every ring empty, but a shut-down hart's inbound leftovers, whose
   requests hart 0 answered at its SHUTDOWN; every hart at rest; nothing
   in flight at hart 0. *)
Definition quiet (c : config) (s : sys) : Prop :=
  forall d, d < c_n c ->
  s_out s d = [] /\ (h_ph (s_hart s d) <> PStop -> s_in s d = []) /\
  rests (h_ph (s_hart s d)) = true /\ no_flight (s_track s d) = true.

Lemma no_flight_spec : forall k, no_flight k = true <->
  t_pend k = None /\ t_await k = false /\ t_notice k = None /\
  t_post k = false /\ t_ph k <> CRestarting.
Proof.
  intros k. unfold no_flight. rewrite !andb_true_iff, !negb_true_iff.
  rewrite involved_false. destruct (cphase_eqb (t_ph k) CRestarting) eqn:C.
  - apply cphase_eqb_spec in C. intuition congruence.
  - assert (t_ph k <> CRestarting) by (intro E; apply cphase_eqb_spec in E;
      congruence). intuition congruence.
Qed.

(* ------------------------------------------------------------------ *)
(* The measure                                                         *)
(* ------------------------------------------------------------------ *)

(* The sum of f over the VS domains below n. *)
Fixpoint lsum (n : nat) (f : nat -> nat) : nat :=
  match n with 0 => 0 | S m => lsum m f + f m end.

(* The sum of a weight over a ring. *)
Definition wsum {A : Type} (w : A -> nat) (l : list A) : nat :=
  fold_right (fun r a => w r + a) 0 l.

(* The weights, for n VS domains. A hart's phase weighs the steps that
   take it to rest. Each item weighs more than what the harts' steps that
   take it leave in its place: a request, more than a decided restart, an
   order, or an answer; a decided restart, more than its RESTART;
   RESTART, more than the restart's completion point; that point, more
   than RESTARTED and the phase after it; RESTARTED, more than an answer
   and n notices; an order or a NOTIFY, more than its report and its
   target's phase after it; a notice, more than its receipt; a report or
   SHUTDOWN, more than an answer; an answer, more than its waiting
   hart's phase. A record posted to an inbound ring adds at most 2 to its
   hart's wake. *)
Definition pw (n : nat) (p : phase) : nat :=
  match p with
  | PVS | PPaused | PTerm | PStop => 0
  | PFirst | PHS => 1
  | PBoot | PWait _ => 2
  | PDone _ => 4 * n + 6
  end.

(* A hart that must exit its VS domain, after its install, its first
   entry, or its report, to take the records in its inbound ring. *)
Definition wake (p : phase) (i : list irec) : nat :=
  match p with
  | PBoot | PFirst | PVS | PDone _ => if is_nil i then 0 else 2
  | _ => 0
  end.

Definition iw (n : nat) (r : irec) : nat :=
  match r with
  | IOrder FRestart _ _ => 4 * n + 9
  | IOrder _ _ _ => 6
  | INotify _ _ _ _ tag => if tag then 2 else 6
  | IAnswer _ _ _ _ => 1
  end.

Definition ow (n : nat) (r : orec) : nat :=
  match r with
  | ORequest _ => 4 * n + 13
  | OReport _ _ _ | OShutdown _ => 4
  | ONoticed _ _ _ => 1
  | ORestarted _ _ => 4 * n + 4
  end.

(* A decided restart whose RESTART is still to be posted. *)
Definition tw (n : nat) (k : track) : nat :=
  if t_post k then 4 * n + 12 else 0.

(* The weight at VS domain d, and the measure. *)
Definition dw (n : nat) (s : sys) (d : nat) : nat :=
  pw n (h_ph (s_hart s d)) + wake (h_ph (s_hart s d)) (s_in s d) +
  wsum (iw n) (s_in s d) + wsum (ow n) (s_out s d) + tw n (s_track s d).

Definition measure (n : nat) (s : sys) : nat := lsum n (dw n s).

(* ------------------------------------------------------------------ *)
(* Sums                                                                *)
(* ------------------------------------------------------------------ *)

Lemma lsum_ext : forall n f g, (forall d, d < n -> f d = g d) ->
  lsum n f = lsum n g.
Proof.
  induction n as [|n IH]; intros f g E; cbn; [reflexivity|].
  rewrite (IH f g), (E n); [reflexivity|lia|]. intros d D. apply E. lia.
Qed.

(* A change at one VS domain k below n moves the sum by its change
   there. *)
Lemma lsum_one : forall n f g k, k < n -> (forall d, d <> k -> f d = g d) ->
  lsum n f + g k = lsum n g + f k.
Proof.
  induction n as [|n IH]; intros f g k K E; [lia|]. cbn.
  destruct (Nat.eq_dec k n) as [->|N].
  - rewrite (lsum_ext n f g); [lia|]. intros d D. apply E. lia.
  - rewrite (E n) by congruence. specialize (IH f g k ltac:(lia) E). lia.
Qed.

Lemma lsum_le : forall n f g w, (forall d, d < n -> f d <= g d + w) ->
  lsum n f <= lsum n g + n * w.
Proof.
  induction n as [|n IH]; intros f g w E; cbn; [lia|].
  specialize (IH f g w (fun d D => E d ltac:(lia))).
  specialize (E n ltac:(lia)). lia.
Qed.

Lemma wsum_app : forall (A : Type) (w : A -> nat) l1 l2,
  wsum w (l1 ++ l2) = wsum w l1 + wsum w l2.
Proof.
  intros A w l1 l2. unfold wsum. induction l1 as [|r l1 IH]; cbn; lia.
Qed.

Lemma wsum_cons : forall (A : Type) (w : A -> nat) r l,
  wsum w (r :: l) = w r + wsum w l.
Proof.
  reflexivity.
Qed.

Lemma wake_le : forall p i, wake p i <= 2.
Proof.
  intros [| | | | | | | |] i; cbn; try destruct (is_nil i); lia.
Qed.

(* ------------------------------------------------------------------ *)
(* The measure under each change of the state                          *)
(* ------------------------------------------------------------------ *)

(* A change at one VS domain d: below n, the measure moves by the
   change of its weight there; at any d, it grows by no more than that
   change. *)
Lemma m_one : forall n s s' d, d < n ->
  (forall x, x <> d -> dw n s' x = dw n s x) ->
  measure n s' + dw n s d = measure n s + dw n s' d.
Proof.
  intros n s s' d D E. apply lsum_one; assumption.
Qed.

Lemma m_lt : forall n s s' d, d < n ->
  (forall x, x <> d -> dw n s' x = dw n s x) -> dw n s' d < dw n s d ->
  measure n s' < measure n s.
Proof.
  intros n s s' d D E L. pose proof (m_one n s s' d D E). lia.
Qed.

Lemma m_inc : forall n s s' d w,
  (forall x, x <> d -> dw n s' x = dw n s x) ->
  dw n s' d <= dw n s d + w -> measure n s' <= measure n s + w.
Proof.
  intros n s s' d w E L. destruct (Nat.lt_ge_cases d n) as [D|D].
  - pose proof (m_one n s s' d D E). lia.
  - unfold measure. rewrite (lsum_ext n (dw n s') (dw n s)); [lia|].
    intros x X. apply E. lia.
Qed.

(* Hart 0's track of a VS domain, written with the same RESTART still to
   post, or with any; a record posted to an inbound ring; the restart's
   notices. *)
Lemma mle_track_same : forall n s x k b, t_post k = t_post (s_track s x) ->
  measure n s <= b -> measure n (set_track s x k) <= b.
Proof.
  intros n s x k b P M.
  enough (measure n (set_track s x k) = measure n s) by lia.
  unfold measure. apply lsum_ext. intros d _. unfold dw. sys_simp.
  destruct (Nat.eq_dec d x) as [->|X]; upd_simp; [|reflexivity].
  unfold tw. rewrite P. reflexivity.
Qed.

Lemma mle_track : forall n s x k b, measure n s <= b ->
  measure n (set_track s x k) <= b + tw n k.
Proof.
  intros n s x k b M.
  enough (measure n (set_track s x k) <= measure n s + tw n k) by lia.
  apply (m_inc n s _ x).
  - intros d X. unfold dw. sys_simp. upd_simp. reflexivity.
  - unfold dw. sys_simp. upd_simp. lia.
Qed.

Lemma mle_post_in : forall n s x r b, measure n s <= b ->
  measure n (post_in s x r) <= b + iw n r + 2.
Proof.
  intros n s x r b M.
  enough (measure n (post_in s x r) <= measure n s + (iw n r + 2)) by lia.
  apply (m_inc n s _ x).
  - intros d X. unfold dw. sys_simp. upd_simp. reflexivity.
  - unfold dw. sys_simp. upd_simp. rewrite wsum_app. cbn.
    pose proof (wake_le (h_ph (s_hart s x)) (s_in s x ++ [r])). lia.
Qed.

Lemma mle_notices : forall n s y run b, measure n s <= b ->
  measure n (notices s y run) <= b + 4 * n.
Proof.
  intros n s y run b M.
  enough (measure n (notices s y run) <= measure n s + n * 4) by lia.
  apply lsum_le. intros d _. unfold dw, notices.
  cbn [s_hart s_in s_out s_track]. rewrite wsum_app.
  assert (T : t_post (notice_track (s_seal s) y run d (s_track s d)) =
              t_post (s_track s d)).
  { unfold notice_track. destruct (_ && _ && _); reflexivity. }
  unfold tw. rewrite T.
  assert (N : wsum (iw n) (notice_in (s_seal s) y run d (s_track s d)) <= 2).
  { unfold notice_in. destruct (c_rbit _ _ _); [destruct (_ && _)|]; cbn;
      lia. }
  pose proof (wake_le (h_ph (s_hart s d))
    (s_in s d ++ notice_in (s_seal s) y run d (s_track s d))). lia.
Qed.

(* Hart 0's take of the head of e's outbound ring removes its weight. *)
Lemma m_take : forall n s e r rest, e < n -> s_out s e = r :: rest ->
  measure n (set_out (set_track s e (set_taken (S (t_taken (s_track s e)))
    (s_track s e))) e rest) + ow n r = measure n s.
Proof.
  intros n s e r rest E O.
  set (s0 := set_out (set_track s e (set_taken (S (t_taken (s_track s e)))
    (s_track s e))) e rest).
  assert (E1 : forall x, x <> e -> dw n s0 x = dw n s x).
  { intros x X. unfold dw, s0. sys_simp. upd_simp. reflexivity. }
  pose proof (m_one n s s0 e E E1) as M.
  assert (H : dw n s e = dw n s0 e + ow n r).
  { unfold dw, s0, tw. sys_simp. upd_simp. rewrite O, wsum_cons. cbn.
    lia. }
  lia.
Qed.

(* ------------------------------------------------------------------ *)
(* Each of the harts' steps lowers the measure, or fails the boot      *)
(* ------------------------------------------------------------------ *)

(* A function of the state, by the cases of its tests. *)
Ltac branch :=
  cbv beta zeta;
  repeat match goal with
  | |- context [if ?b then _ else _] => destruct b
  | |- context [match ?x with Some _ => _ | None => _ end] => destruct x
  | |- context [match ?x with (_, _) => _ end] => destruct x
  end.

(* A bound of the measure of a state built by hart 0's writes. *)
Ltac mle :=
  repeat first [ apply mle_notices | apply mle_post_in
    | apply mle_track_same; [reflexivity|] | apply mle_track ];
  apply le_n.

(* Hart 0's take of one record. *)
Lemma take_record_dec : forall n s e pos r,
  s_failed (take_record s e pos r) = true \/
  measure n (take_record s e pos r) < measure n s + ow n r.
Proof.
  intros n s e pos r.
  destruct r as [q|f m rq|m y yr|m dr|m];
    cbv beta zeta iota delta [take_record on_request deliver answer_to await
      on_report on_noticed on_restarted on_shutdown];
    branch; first [left; reflexivity | right; eapply Nat.le_lt_trans; [mle|];
      unfold tw; try destruct (q_fn q); cbn; lia].
Qed.

Lemma dec_take : forall n s e s', e < n -> step s (LTake e) = Some s' ->
  s_failed s' = true \/ measure n s' < measure n s.
Proof.
  intros n s e s' E S. apply step_take_inv in S.
  destruct S as [_ [_ [r [rest [O ->]]]]].
  destruct (take_record_dec n (set_out (set_track s e (set_taken
    (S (t_taken (s_track s e))) (s_track s e))) e rest) e
    (t_taken (s_track s e)) r) as [F|L]; [left; exact F|right].
  pose proof (m_take n s e r rest E O). lia.
Qed.

Lemma dec_post : forall n s t s', t < n -> step s (LPost t) = Some s' ->
  s_failed s' = true \/ measure n s' < measure n s.
Proof.
  intros n s t s' T S. apply step_post_inv in S.
  destruct S as [_ [_ [Po [_ [[p [_ ->]]|[_ ->]]]]]];
    [right|left; reflexivity].
  set (s1 := set_track s t (set_post false (s_track s t))).
  assert (E1 : forall x, x <> t -> dw n s1 x = dw n s x).
  { intros x X. unfold dw, s1. sys_simp. upd_simp. reflexivity. }
  pose proof (m_one n s s1 t T E1) as M.
  assert (D : dw n s t = dw n s1 t + (4 * n + 12)).
  { unfold dw, s1, tw. sys_simp. upd_simp. rewrite Po. cbn. lia. }
  pose proof (mle_post_in n s1 t (IOrder FRestart (p_req p)
    (t_run (s_track s t))) (measure n s1) (le_n _)) as P.
  cbn [iw] in P. lia.
Qed.

(* A VS-domain hart's take of one record. *)
Lemma dec_serve : forall n s d s', d < n -> step s (LServe d) = Some s' ->
  s_failed s' = true \/ measure n s' < measure n s.
Proof.
  intros n s d s' D S. apply step_serve_inv in S.
  destruct S as [_ [_ [Sv [r [rest [I ->]]]]]]. unfold serve_one.
  destruct (h_ph (s_hart s d)) as [| | | |w| | | |dr] eqn:P;
    try discriminate Sv;
    destruct r as [[] rq m|y yr b m tag|sq a m tr]; cbn; branch;
    first [left; reflexivity | right; apply (m_lt n s _ d D);
      [intros x X; unfold dw; sys_simp; upd_simp; reflexivity
      |unfold dw, tw; sys_simp; upd_simp; cbn; rewrite ?I, ?P, ?wsum_cons,
         ?wsum_app; cbn; try destruct (is_nil rest); lia]].
Qed.

(* The boot's install; an entry, from HS mode only with nothing to
   take; an exit, with records to take; the restart's report. *)
Lemma dec_install : forall n s d s', d < n ->
  step s (LInstall d) = Some s' -> measure n s' < measure n s.
Proof.
  intros n s d s' D S. apply step_install_inv in S.
  destruct S as [_ [_ [P ->]]]. apply (m_lt n s _ d D);
    [intros x X; unfold dw; sys_simp; upd_simp; reflexivity|].
  unfold dw, tw. sys_simp. upd_simp. cbn. rewrite P. cbn.
  destruct (is_nil (s_in s d)); lia.
Qed.

Lemma dec_enter : forall n s d s', d < n -> step s (LEnter d) = Some s' ->
  (h_ph (s_hart s d) = PHS -> s_in s d = []) -> measure n s' < measure n s.
Proof.
  intros n s d s' D S N. apply step_enter_inv in S.
  destruct S as [_ [_ [P [_ ->]]]]. apply (m_lt n s _ d D);
    [intros x X; unfold dw; sys_simp; upd_simp; reflexivity|].
  unfold dw, tw. sys_simp. upd_simp. cbn.
  destruct P as [P|P]; [|rewrite (N P)]; rewrite P; cbn;
    try destruct (is_nil (s_in s d)); lia.
Qed.

Lemma dec_exit : forall n s d s', d < n -> step s (LExit d) = Some s' ->
  s_in s d <> [] -> measure n s' < measure n s.
Proof.
  intros n s d s' D S N. apply step_exit_inv in S.
  destruct S as [_ [_ [P ->]]]. apply (m_lt n s _ d D);
    [intros x X; unfold dw; sys_simp; upd_simp; reflexivity|].
  unfold dw, tw. sys_simp. upd_simp. cbn. rewrite P. cbn.
  destruct (s_in s d); [congruence|]. cbn. lia.
Qed.

Lemma dec_report : forall n s d s', d < n ->
  step s (LReport d) = Some s' -> measure n s' < measure n s.
Proof.
  intros n s d s' D S. apply step_report_inv in S.
  destruct S as [_ [_ [dr [P ->]]]]. apply (m_lt n s _ d D);
    [intros x X; unfold dw; sys_simp; upd_simp; reflexivity|].
  unfold dw, tw. sys_simp. upd_simp. rewrite P, wsum_app. cbn.
  destruct (is_nil (s_in s d)); lia.
Qed.

(* ------------------------------------------------------------------ *)
(* Nothing in flight once every ring is taken                          *)
(* ------------------------------------------------------------------ *)

(* Hart 0 has taken every outbound ring, each hart that is not shut down
   has taken its inbound ring, no RESTART waits to be posted, and no hart
   is at a restart's completion point. *)
Definition calm (c : config) (s : sys) : Prop :=
  (forall d, s_out s d = []) /\
  (forall d, d < c_n c -> h_ph (s_hart s d) <> PStop -> s_in s d = []) /\
  (forall d, d < c_n c -> t_post (s_track s d) = false) /\
  (forall d dr, d < c_n c -> h_ph (s_hart s d) <> PDone dr).

Lemma calm_in : forall c s d, calm c s -> d < c_n c ->
  h_ph (s_hart s d) = PStop \/ s_in s d = [].
Proof.
  intros c s d [_ [In _]] D.
  destruct (h_ph (s_hart s d)) eqn:P; try (left; reflexivity); right;
    (apply In; [exact D|congruence]).
Qed.

(* A shut-down hart whose outbound ring is taken is stopped at hart 0,
   with nothing pending on it and no notice to it. *)
Lemma calm_stop : forall c s d, inv c s -> s_out s d = [] ->
  h_ph (s_hart s d) = PStop ->
  t_pend (s_track s d) = None /\ t_notice (s_track s d) = None.
Proof.
  intros c s d I O P. pose proof (inv_proto _ _ I d) as Pr.
  rewrite P in Pr. cbn [pclass] in Pr.
  pose proof (pr_wait _ _ _ _ _ _ _ _ Pr) as W. cbn [wait_ok] in W.
  rewrite O in W. cbn in W. destruct W as [W|W]; [|congruence].
  pose proof (pr_stop _ _ _ _ _ _ _ _ Pr W) as St. cbn [stop_ok] in St.
  tauto.
Qed.

Lemma pclass_done : forall p dr, pclass p = PDone dr -> p = PDone dr.
Proof.
  intros [| | | | | | | |] dr E; cbn in E; congruence.
Qed.

(* No request is pending: its order, its report, its RESTART, the
   restart's completion point, or RESTARTED would be on its way. *)
Lemma calm_pend : forall c s t p, inv c s -> calm c s ->
  t_pend (s_track s t) = Some p -> False.
Proof.
  intros c s t p I C E. pose proof C as [O [_ [Po Dn]]].
  pose proof (inv_proto _ _ I t) as Pr.
  destruct (pr_pend _ _ _ _ _ _ _ _ Pr p E) as [T [_ [_ [_ [Rf _]]]]].
  destruct (calm_in c s t C T) as [Ps|Ni];
    [destruct (calm_stop c s t I (O t) Ps) as [N _]; congruence|].
  destruct (func_eqb (p_fn p) FRestart) eqn:R.
  - apply func_eqb_spec in R. specialize (Rf R). unfold rst_flow in Rf.
    rewrite Ni, (O t) in Rf.
    destruct Rf as [[Rp _]|[[_ [Ri _]]|[[_ [_ [_ [[dr Rd] _]]]]|
      [_ [_ [_ [_ [dr [rest [Ro _]]]]]]]]]].
    + rewrite (Po t T) in Rp. discriminate Rp.
    + discriminate Ri.
    + exact (Dn t dr T (pclass_done _ _ Rd)).
    + discriminate Ro.
  - pose proof (pr_ord _ _ _ _ _ _ _ _ Pr) as Of. unfold ord_flow in Of.
    rewrite E in Of. cbv iota beta in Of. rewrite R in Of.
    rewrite Ni, (O t) in Of. cbn in Of.
    destruct Of as [[Of _]|[_ Of]]; discriminate Of.
Qed.

(* No notice is in flight, no answer awaited, no VS domain restarting,
   and no hart waiting. *)
Lemma calm_notice : forall c s x y yr, inv c s -> calm c s ->
  t_notice (s_track s x) = Some (y, yr) -> False.
Proof.
  intros c s x y yr I C E. pose proof C as [O _].
  pose proof (inv_proto _ _ I x) as Pr.
  destruct (pr_notice _ _ _ _ _ _ _ _ Pr y yr E) as [_ [X _]].
  destruct (calm_in c s x C X) as [Ps|Ni];
    [destruct (calm_stop c s x I (O x) Ps) as [_ N]; congruence|].
  pose proof (pr_ntc _ _ _ _ _ _ _ _ Pr) as Nf. unfold ntc_flow in Nf.
  rewrite E, Ni, (O x) in Nf. cbn in Nf.
  destruct Nf as [rb [_ [[Nf _]|[_ Nf]]]]; discriminate Nf.
Qed.

Lemma calm_await : forall c s r, inv c s -> calm c s ->
  t_await (s_track s r) = true -> False.
Proof.
  intros c s r I C A. destruct (ln_await _ (inv_links _ _ I) r A)
    as [t [p [E _]]].
  exact (calm_pend c s t p I C E).
Qed.

Lemma calm_restarting : forall c s d, inv c s -> calm c s ->
  t_ph (s_track s d) = CRestarting -> False.
Proof.
  intros c s d I C R.
  pose proof (pr_restarting _ _ _ _ _ _ _ _ (inv_proto _ _ I d) R) as N.
  destruct (t_pend (s_track s d)) as [p|] eqn:E;
    [exact (calm_pend c s d p I C E)|congruence].
Qed.

Lemma calm_wait : forall c s d w, inv c s -> calm c s -> d < c_n c ->
  h_ph (s_hart s d) = PWait w -> False.
Proof.
  intros c s d w I C D P. pose proof C as [O [In _]].
  assert (Ni : s_in s d = []) by (apply In; [exact D|congruence]).
  pose proof (inv_proto _ _ I d) as Pr. rewrite P in Pr. cbn [pclass] in Pr.
  pose proof (pr_wait _ _ _ _ _ _ _ _ Pr) as W. cbn [wait_ok] in W.
  rewrite (O d), Ni in W. cbn in W.
  destruct W as [[q [W _]]|[[_ [A _]]|[[_ [R _]]|W]]].
  - discriminate W.
  - exact (calm_await c s d I C A).
  - exact (calm_restarting c s d I C R).
  - congruence.
Qed.

(* The phases from which a hart moves on by its own step alone: the
   boot's install, an entry, the restart's report. *)
Definition moves (p : phase) : bool :=
  match p with PBoot | PFirst | PHS | PDone _ => true | _ => false end.

Lemma calm_quiet : forall c s, inv c s -> calm c s ->
  (forall d, d < c_n c -> moves (h_ph (s_hart s d)) = false) -> quiet c s.
Proof.
  intros c s I C M d D. pose proof C as [O [In [Po _]]].
  split; [exact (O d)|]. split; [apply In; exact D|]. split.
  - specialize (M d D). destruct (h_ph (s_hart s d)) eqn:P;
      try discriminate M; try reflexivity.
    exfalso. exact (calm_wait c s d _ I C D P).
  - apply no_flight_spec. repeat split.
    + destruct (t_pend (s_track s d)) as [p|] eqn:E; [|reflexivity].
      exfalso. exact (calm_pend c s d p I C E).
    + destruct (t_await (s_track s d)) eqn:A; [|reflexivity].
      exfalso. exact (calm_await c s d I C A).
    + destruct (t_notice (s_track s d)) as [[y yr]|] eqn:E; [|reflexivity].
      exfalso. exact (calm_notice c s d y yr I C E).
    + exact (Po d D).
    + intros R. exact (calm_restarting c s d I C R).
Qed.

(* ------------------------------------------------------------------ *)
(* In each live state that is not quiet, a step that lowers it         *)
(* ------------------------------------------------------------------ *)

(* A test of the VS domains below n: some passes it, or none does. *)
Lemma search : forall (f : nat -> bool) n,
  (exists d, d < n /\ f d = true) \/ (forall d, d < n -> f d = false).
Proof.
  intros f n. induction n as [|n [[d [D F]]|N]].
  - right. intros d D. lia.
  - left. exists d. split; [lia|exact F].
  - destruct (f n) eqn:F.
    + left. exists n. split; [lia|exact F].
    + right. intros d D. destruct (Nat.eq_dec d n) as [->|E]; [exact F|].
      apply N. lia.
Qed.

(* A hart's own step, enabled at s, that fails the boot or lowers the
   measure. *)
Definition lowers (c : config) (s : sys) : Prop :=
  exists l s', hart_label l = true /\ step s l = Some s' /\
    (s_failed s' = true \/ measure (c_n c) s' < measure (c_n c) s).

(* After its boot's install, a hart is installed with its published
   G-stage root. *)
Lemma installed_at : forall c s d, inv c s -> h_ph (s_hart s d) <> PBoot ->
  installedb (s_pub s d) d (s_hart s d) = true.
Proof.
  intros c s d I P. rewrite (inv_pub _ _ I d).
  destruct (inv_local _ _ I d) as [_ [_ [_ [_ [L _]]]]].
  unfold installedb. rewrite L. unfold inst_of.
  destruct (h_ph (s_hart s d)); [congruence|..]; apply Nat.eqb_refl.
Qed.

(* A label of a VS domain below c_n c, at a live state, reaches its own
   step function. *)
Ltac open_step I F D :=
  unfold step; rewrite F; cbv iota beta; rewrite (inv_seal _ _ I);
  rewrite (proj2 (Nat.ltb_lt _ _) D).

Lemma go_install : forall c s d, inv c s -> s_failed s = false ->
  d < c_n c -> h_ph (s_hart s d) = PBoot -> lowers c s.
Proof.
  intros c s d I F D P.
  assert (S : exists s', step s (LInstall d) = Some s')
    by (open_step I F D; unfold step_install; rewrite P; eexists;
        reflexivity).
  destruct S as [s' S]. exists (LInstall d), s'.
  exact (conj eq_refl (conj S (or_intror (dec_install _ s d s' D S)))).
Qed.

Lemma go_enter : forall c s d, inv c s -> s_failed s = false ->
  d < c_n c -> h_ph (s_hart s d) = PFirst \/
  (h_ph (s_hart s d) = PHS /\ s_in s d = []) -> lowers c s.
Proof.
  intros c s d I F D P.
  assert (S : exists s', step s (LEnter d) = Some s').
  { open_step I F D. unfold step_enter.
    rewrite (installed_at c s d I) by (destruct P as [P|[P _]]; congruence).
    destruct P as [P|[P _]]; rewrite P; eexists; reflexivity. }
  destruct S as [s' S]. exists (LEnter d), s'.
  refine (conj eq_refl (conj S (or_intror (dec_enter _ s d s' D S _)))).
  intros Q. destruct P as [P|[_ N]]; [congruence|exact N].
Qed.

Lemma go_report : forall c s d dr, inv c s -> s_failed s = false ->
  d < c_n c -> h_ph (s_hart s d) = PDone dr -> lowers c s.
Proof.
  intros c s d dr I F D P.
  assert (S : exists s', step s (LReport d) = Some s')
    by (open_step I F D; unfold step_report; rewrite P; eexists;
        reflexivity).
  destruct S as [s' S]. exists (LReport d), s'.
  exact (conj eq_refl (conj S (or_intror (dec_report _ s d s' D S)))).
Qed.

(* In order: hart 0 takes an outbound record; a hart that is not shut
   down takes an inbound one, after its install, entry, exit, or report;
   hart 0 posts a decided RESTART, every outbound ring being taken; a
   hart moves on by its install, an entry, or its report; else the state
   is calm, and so quiet. *)
Lemma progress_step : forall c s, inv c s -> s_failed s = false ->
  quiet c s \/ lowers c s.
Proof.
  intros c s I F.
  destruct (search (fun e => negb (is_nil (s_out s e))) (c_n c))
    as [[e [E Ne]]|Oz].
  { right. destruct (s_out s e) as [|r rest] eqn:O; [discriminate Ne|].
    assert (S : exists s', step s (LTake e) = Some s')
      by (open_step I F E; unfold step_take; rewrite O; eexists;
          reflexivity).
    destruct S as [s' S]. exists (LTake e), s'.
    exact (conj eq_refl (conj S (dec_take _ s e s' E S))). }
  assert (Oall : forall d, s_out s d = []).
  { intros d. destruct (Nat.lt_ge_cases d (c_n c)) as [D|D].
    - specialize (Oz d D). destruct (s_out s d); [reflexivity|discriminate Oz].
    - exact (rg_range _ _ _ (inv_rings _ _ I) d D). }
  destruct (search (fun d => match h_ph (s_hart s d) with
                             | PStop => false
                             | _ => negb (is_nil (s_in s d)) end) (c_n c))
    as [[d [D Hd]]|Iz].
  { right. destruct (s_in s d) as [|r rest] eqn:Iq;
      [destruct (h_ph (s_hart s d)); discriminate Hd|].
    destruct (h_ph (s_hart s d)) eqn:P; try discriminate Hd;
      try (assert (S : exists s', step s (LServe d) = Some s')
             by (open_step I F D; unfold step_serve; rewrite Iq, P;
                 eexists; reflexivity);
           destruct S as [s' S]; exists (LServe d), s';
           exact (conj eq_refl (conj S (dec_serve _ s d s' D S)))).
    - exact (go_install c s d I F D P).
    - exact (go_enter c s d I F D (or_introl P)).
    - assert (S : exists s', step s (LExit d) = Some s')
        by (open_step I F D; unfold step_exit; rewrite P; eexists;
            reflexivity).
      destruct S as [s' S]. exists (LExit d), s'.
      exact (conj eq_refl (conj S (or_intror (dec_exit _ s d s' D S
        ltac:(congruence))))).
    - exact (go_report c s d _ I F D P). }
  assert (Iall : forall d, d < c_n c -> h_ph (s_hart s d) <> PStop ->
                 s_in s d = []).
  { intros d D Ns. specialize (Iz d D). cbv beta in Iz.
    destruct (h_ph (s_hart s d)); try congruence;
      apply negb_false_iff, is_nil_spec in Iz; exact Iz. }
  destruct (search (fun t => t_post (s_track s t)) (c_n c))
    as [[t [T Pt]]|Pz].
  { right. assert (Dr : drained s t = true).
    { apply drained_spec. intros x _ _.
      pose proof (rg_mark _ _ _ (inv_rings _ _ I) t x) as Mk.
      rewrite (Oall x) in Mk. cbn in Mk. lia. }
    assert (S : exists s', step s (LPost t) = Some s').
    { open_step I F T. unfold step_post. rewrite Pt, Dr. cbn.
      destruct (t_pend (s_track s t)); eexists; reflexivity. }
    destruct S as [s' S]. exists (LPost t), s'.
    exact (conj eq_refl (conj S (dec_post _ s t s' T S))). }
  destruct (search (fun d => moves (h_ph (s_hart s d))) (c_n c))
    as [[d [D Md]]|Mz].
  { right. destruct (h_ph (s_hart s d)) eqn:P; try discriminate Md.
    - exact (go_install c s d I F D P).
    - exact (go_enter c s d I F D (or_introl P)).
    - exact (go_enter c s d I F D (or_intror (conj P
        (Iall d D ltac:(congruence))))).
    - exact (go_report c s d _ I F D P). }
  left. apply calm_quiet; [exact I| |exact Mz].
  split; [exact Oall|]. split; [exact Iall|]. split; [exact Pz|].
  intros x dr X P. specialize (Mz x X). rewrite P in Mz. discriminate Mz.
Qed.

(* ------------------------------------------------------------------ *)
(* The harts' own steps reach a quiet state, or a failed boot          *)
(* ------------------------------------------------------------------ *)

Lemma hrun_reach : forall c s s', reach c s -> hrun s s' -> reach c s'.
Proof.
  intros c s s' R H. induction H as [s|s l s1 s2 _ S _ IH]; [exact R|].
  exact (IH (reach_step c s l s1 R S)).
Qed.

Lemma reach_quiet : forall c s, wf c -> reach c s ->
  exists s', hrun s s' /\ (s_failed s' = true \/ quiet c s').
Proof.
  intros c s W R.
  assert (G : forall b s0, measure (c_n c) s0 < b -> reach c s0 ->
    exists s', hrun s0 s' /\ (s_failed s' = true \/ quiet c s')).
  { induction b as [|b IH]; intros s0 M R0; [lia|].
    destruct (s_failed s0) eqn:F.
    - exists s0. split; [constructor|left; exact F].
    - destruct (progress_step c s0 (inv_reach c s0 W R0 F) F)
        as [Q|[l [s1 [Hl [S [D|D]]]]]].
      + exists s0. split; [constructor|right; exact Q].
      + exists s1. split; [exact (hrun_cons s0 l s1 s1 Hl S (hrun_nil s1))|].
        left. exact D.
      + destruct (IH s1 ltac:(lia) (reach_step c s0 l s1 R0 S))
          as [s' [H Q]].
        exists s'. exact (conj (hrun_cons s0 l s1 s' Hl S H) Q). }
  exact (G (S (measure (c_n c) s)) s (Nat.lt_succ_diag_r _) R).
Qed.
