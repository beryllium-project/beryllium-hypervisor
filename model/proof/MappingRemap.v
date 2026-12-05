(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the scenario remap (planning/mvp-m16-design.md, 4.10) as an
 * instance of MappingModel.v's model: that it is well formed, its
 * changes' steps, and that the honest model runs it to its end; and the
 * controls of the design's fact F-32, and nine more, each a run of one
 * of the two variants that breaks a claim of MappingClaims.v, which keeps
 * the premise that the variant drops.
 * remap: two VS domains and one page P, page 0 here. State A: VS domain
 * 0 may read and write P. B: VS domain 1 may read P. C: both may read
 * P. Changes: A to B, B to C, C to A. The roots are labels, and only
 * their equalities matter: VS domain 0 has three, 10, 11, and 12, for
 * A, B, and C, which stand for the hgatp values that the generator
 * derives, 0x8000100000102020, 0x80001000001020c8, and
 * 0x80001000001020d0; VS domain 1 has two, 20 for A and 21 for B and
 * C, which give it the same mappings, standing for 0x8000200000102030
 * and 0x80002000001020e8. The values themselves are not used: nat is
 * unary.
 * Imports: the standard library and the Mapping modules before it.
 *)

From Stdlib Require Import Bool List PeanoNat Lia.
Require Import MappingModel MappingFacts MappingLocal MappingProtocol MappingSimulation
  MappingProgress MappingClaims.
Import ListNotations.

Definition remap : scenario := {|
  sc_ndom := 2;
  sc_states := [[(0, 0, KRead); (0, 0, KWrite)]; [(1, 0, KRead)];
                [(0, 0, KRead); (1, 0, KRead)]];
  sc_changes := [(0, 1); (1, 2); (2, 0)];
  sc_root := fun i d => match d with
                        | 0 => 10 + i
                        | _ => match i with 0 => 20 | _ => 21 end
                        end
|}.

(* ------------------------------------------------------------------ *)
(* Tactics for remap's runs, each one step of the constructor named    *)
(* ------------------------------------------------------------------ *)

Ltac in_list := try unfold has; try unfold state; cbn; repeat (first [left; reflexivity | right]).

Ltac in_cases H :=
  cbn in H; repeat (destruct H as [H | H]; [inversion H; subst |]); try contradiction.

(* After each step the state is put in normal form, so that a run's
   later states do not hold its earlier ones many times over. *)
Ltac norm_state :=
  lazymatch goal with
  | |- run ?sc ?va ?s ?tr ?s' => let s2 := eval vm_compute in s in change (run sc va s2 tr s')
  end.

Ltac go_read d :=
  eapply run_cons;
  [apply (st_hart _ _ _ d); eapply hs_read; [reflexivity | reflexivity | cbn; lia | reflexivity] |];
  norm_state.

Ltac go_write d w :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply (hs_write _ _ _ _ _ _ _ _ w); reflexivity |];
  norm_state.

Ltac go_fence d :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply hs_fence; reflexivity |]; norm_state.

Ltac go_skip d :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply hs_fence_skipped; reflexivity |];
  norm_state.

Ltac go_back d :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply hs_readback; reflexivity |]; norm_state.

Ltac go_note d :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply hs_note; reflexivity |]; norm_state.

Ltac go_record d :=
  eapply run_cons; [apply (st_hart _ _ _ d); eapply hs_record; reflexivity |]; norm_state.

(* A hart's whole step that writes w, with its fence, or with its fence
   skipped. *)
Ltac go_step d w := go_read d; go_write d w; go_fence d; go_back d; go_note d; go_record d.

Ltac go_step_skipped d w :=
  go_read d; go_write d w; go_skip d; go_back d; go_note d; go_record d.

Ltac go_ask :=
  eapply run_cons;
  [eapply st_ctl; eapply cs_ask; [reflexivity | reflexivity | vm_compute; lia | vm_compute; lia] |];
  norm_state.

Ltac go_take := eapply run_cons; [eapply st_ctl; eapply cs_take; reflexivity |]; norm_state.

Ltac go_forge d i n :=
  eapply run_cons; [eapply st_ctl; apply (cs_forge _ _ _ _ _ d i n); reflexivity |];
  norm_state.

Ltac go_fill d p k i :=
  eapply run_cons;
  [apply (st_fill _ _ _ d p k);
   [cbn; discriminate | left; exists i; split; [cbn; lia | split; [reflexivity | in_list]]] |];
  norm_state.

Ltac go_access d e :=
  eapply run_cons; [apply (st_access _ _ _ d e); [reflexivity | in_list] |]; norm_state.

Lemma has_inb : forall sc i d p k, has sc i d p k <-> inb (d, p, k) (state sc i) = true.
Proof.
  intros sc i d p k. unfold has. symmetry. apply inb_in.
Qed.

(* A right that a state gives, and one that it does not. *)
Ltac yes_right := apply has_inb; vm_compute; reflexivity.

Ltac no_right := let H := fresh in intros H; apply has_inb in H; vm_compute in H; discriminate H.

(* Two states that do not give a VS domain the same mappings: the read or
   the write of page 0 tells them apart. *)
Ltac distinguish_by Hs k :=
  let Hx := fresh in
  pose proof (Hs 0 k) as Hx; rewrite !has_inb in Hx; vm_compute in Hx;
  first [discriminate (proj1 Hx eq_refl) | discriminate (proj2 Hx eq_refl)].

Ltac distinguish Hs := first [distinguish_by Hs KRead | distinguish_by Hs KWrite].

(* ------------------------------------------------------------------ *)
(* remap                                                               *)
(* ------------------------------------------------------------------ *)

(* By cases: each state, each pair of states and VS domain, and each
   change. *)
Theorem remap_wf : wf remap.
Proof.
  unfold wf. splits.
  - cbn. lia.
  - cbn. lia.
  - intros i d p k Hi Hh. unfold has, state in Hh.
    destruct i as [| [| [| i]]]; [in_cases Hh; cbn; lia .. | cbn in Hi; lia].
  - intros i j d Hi Hj Hd.
    destruct i as [| [| [| i]]]; [| | | cbn in Hi; lia];
    (destruct j as [| [| [| j]]]; [| | | cbn in Hj; lia]);
    (destruct d as [| [| d]]; try (cbn in Hd; lia));
    (split; [intros Heq; vm_compute in Heq;
             first [discriminate Heq | intros p k; rewrite !has_inb; vm_compute; tauto]
            | intros Hs; first [vm_compute; reflexivity | exfalso; distinguish Hs]]).
  - intros j Hj. destruct j as [| [| [| j]]]; [| | | cbn in Hj; lia];
    (splits;
      [cbn; lia | cbn; lia | reflexivity
      | intros [| [| d]]; vm_compute; first [left; reflexivity | right; reflexivity]
      | exists 0; split; [cbn; lia | intros Hs; distinguish Hs]]).
Qed.

Theorem remap_steps : map (steps remap) (sc_changes remap) = [[0; 1]; [0]; [1; 0]].
Proof.
  vm_compute. reflexivity.
Qed.

(* changes_complete for remap: its last change reaches A again. *)
Theorem remap_runs_to_its_end : exists tr s,
  run remap honest (init remap) tr s /\ c_pos (s_ctl s) = length (sc_changes remap) /\
  c_failed (s_ctl s) = false /\ c_state (s_ctl s) = 0 /\
  (forall d, h_phase (s_hart s d) = Guest) /\
  (forall d, d < sc_ndom remap -> h_hgatp (s_hart s d) = sc_root remap 0 d).
Proof.
  destruct (changes_complete remap remap_wf) as [tr [s [Hr [Hp [Hf [Hst [Hg Hh]]]]]]].
  exists tr, s. splits; [exact Hr | exact Hp | exact Hf | rewrite Hst; reflexivity | exact Hg |].
  intros d Hd. rewrite (Hh d Hd), Hst. reflexivity.
Qed.

(* ------------------------------------------------------------------ *)
(* A hart that may skip its fence (fact F-32)                          *)
(* ------------------------------------------------------------------ *)

(* VS domain 0's hardware fills a write of P from A's root; its step of A
   to B skips the fence, its readback passes, and so does the take: it is
   back in its guest with that translation under B's root. *)
Theorem skip_fence_stale_translation : exists tr s e,
  run remap skip_fence (init remap) tr s /\ takenb remap (s_ctl s) 0 = true /\
  h_phase (s_hart s 0) = Guest /\ In e (h_cache (s_hart s 0)) /\
  e_root e <> h_hgatp (s_hart s 0).
Proof.
  eexists. eexists. exists {| e_root := 10; e_page := 0; e_kind := KWrite |}. split.
  - go_fill 0 0 KWrite 0. go_ask. go_step_skipped 0 11. go_take. apply run_nil.
  - splits; [reflexivity | reflexivity | in_list | cbn; discriminate].
Qed.

(* The same run, stopped after VS domain 0's readback: it has written 11
   and read it back, and its cache still holds the entry of root 10. *)
Theorem skip_fence_breaks_switch_freshness_each_hart : exists s d i n v e,
  reachable remap skip_fence s /\ after_step (h_phase (s_hart s d)) i n v /\
  ~ (h_hgatp (s_hart s d) = v /\ (In e (h_cache (s_hart s d)) -> e_root e = v)).
Proof.
  eexists. exists 0, 1, 1, 11, {| e_root := 10; e_page := 0; e_kind := KWrite |}.
  split; [split; [cbn; lia | eexists] |].
  - go_fill 0 0 KWrite 0. go_ask. go_read 0. go_write 0 11. go_skip 0. go_back 0.
    apply run_nil.
  - split; [left; reflexivity |]. intros [_ He]. discriminate (He ltac:(in_list)).
Qed.

(* The skipped fence itself, from Written with that entry in the cache:
   the cache after it is not empty. *)
Theorem skip_fence_breaks_write_keeps_fence_empties : exists s d h' i n v,
  reachable remap skip_fence s /\ hstep remap skip_fence d (s_req s d) (s_hart s d) h' /\
  ~ ((h_phase (s_hart s d) = Checked i n v -> h_cache h' = h_cache (s_hart s d)) /\
     (h_phase (s_hart s d) = Written i n v -> h_cache h' = [])).
Proof.
  eexists. exists 0. eexists. exists 1, 1, 11.
  split; [split; [cbn; lia | eexists] |].
  - go_fill 0 0 KWrite 0. go_ask. go_read 0. go_write 0 11. apply run_nil.
  - split; [eapply hs_fence_skipped; reflexivity |].
    intros [_ Hw]. specialize (Hw eq_refl). vm_compute in Hw. discriminate Hw.
Qed.

(* A use and a withdrawn right, which together break the conclusion of
   change_order. *)
Lemma order_broken : forall sc s d p k d' k',
  can_use sc s d p k -> ~ has sc (fst (cchange sc (s_ctl s))) d p k ->
  withdraws sc (cchange sc (s_ctl s)) d' p k' -> can_use sc s d' p k' ->
  ~ change_order_at sc s.
Proof.
  intros sc s d p k d' k' H1 H2 H3 H4 H. exact (proj1 (H d p k d' k' H1 H2 H3) H4).
Qed.

(* Then VS domain 1 is asked, and completes its step: it can read P,
   which A does not give it, while VS domain 0 can still write P, which A
   to B withdraws. *)
Theorem skip_fence_breaks_change_order : exists s,
  reachable remap skip_fence s /\ ~ change_order_at remap s.
Proof.
  eexists. split.
  - split; [cbn; lia |]. eexists.
    go_fill 0 0 KWrite 0. go_ask. go_step_skipped 0 11. go_take. go_ask. go_step 1 21.
    apply run_nil.
  - apply (order_broken remap _ 1 0 KRead 0 KWrite).
    + split; [reflexivity | right; left; exists 1; split; [cbn; lia | split; [reflexivity |]]].
      yes_right.
    + no_right.
    + split; [yes_right | no_right].
    + split; [reflexivity | left].
      exists {| e_root := 10; e_page := 0; e_kind := KWrite |}.
      split; [in_list | split; reflexivity].
Qed.

(* An atomic run from (0, 0): its accesses at A, then at B, and the one
   change between. *)
Lemma astep_cases : forall sc a l a1, astep sc a l a1 ->
  (l = AChange /\ a1 = (snd (change sc (snd a)), S (snd a))) \/
  (exists d p k, l = AAcc d p k /\ a1 = a /\ has sc (fst a) d p k).
Proof.
  intros sc a l a1 H. destruct H as [pos Hpos | i pos d p k Hh].
  - left. split; reflexivity.
  - right. exists d, p, k. splits; [reflexivity | reflexivity | exact Hh].
Qed.

Lemma arun_pos : forall sc a atr a', arun sc a atr a' -> snd a <= snd a'.
Proof.
  intros sc a atr a' H. induction H as [a | a l a1 atr a2 Hs Hr IH]; [lia |].
  destruct (astep_cases _ _ _ _ Hs) as [[_ ->] | [d [p [k [_ [-> _]]]]]]; cbn in *; lia.
Qed.

(* An atomic run that ends where it began makes no change, so each of
   its accesses is one that its state gives. *)
Lemma arun_stays : forall sc atr a a', arun sc a atr a' -> a' = a ->
  forall x, In x (aaccesses atr) -> has sc (fst a) (fst (fst x)) (snd (fst x)) (snd x).
Proof.
  intros sc. induction atr as [| l atr IH]; intros a a' Ha Hend x Hx;
    [cbn in Hx; contradiction |].
  inversion Ha as [| a0 l0 a1 atr0 a2 Hs Hr]; subst.
  destruct (astep_cases _ _ _ _ Hs) as [[-> ->] | [d [p [k [-> [-> Hh]]]]]].
  - apply arun_pos in Hr. cbn in Hr. lia.
  - destruct Hx as [Hx | Hx]; [subst x; exact Hh | exact (IH _ _ Hr eq_refl x Hx)].
Qed.

Lemma arun_a_to_b : forall atr, arun remap (0, 0) atr (1, 1) ->
  exists l0 l1, aaccesses atr = l0 ++ l1 /\
    (forall x, In x l0 -> has remap 0 (fst (fst x)) (snd (fst x)) (snd x)) /\
    (forall x, In x l1 -> has remap 1 (fst (fst x)) (snd (fst x)) (snd x)).
Proof.
  induction atr as [| l atr IH]; intros Ha; [inversion Ha |].
  inversion Ha as [| a0 l0 a1 atr0 a2 Hs Hr]; subst.
  destruct (astep_cases _ _ _ _ Hs) as [[-> ->] | [d [p [k [-> [-> Hh]]]]]].
  - exists [], (aaccesses atr). split; [reflexivity | split; [intros x [] |]].
    exact (arun_stays remap atr (1, 1) (1, 1) Hr eq_refl).
  - destruct (IH Hr) as [l0' [l1' [Heq [H0 H1]]]].
    exists ((d, p, k) :: l0'), l1'. split; [cbn; rewrite Heq; reflexivity |].
    split; [| exact H1]. intros x [<- | Hx]; [exact Hh | exact (H0 x Hx)].
Qed.

(* No atomic run from (0, 0) to (1, 1) has VS domain 1's read of P and
   then VS domain 0's write of P: the read needs B, and B gives no
   write. *)
Lemma no_atomic_order : forall atr, arun remap (0, 0) atr (1, 1) ->
  aaccesses atr <> [(1, 0, KRead); (0, 0, KWrite)].
Proof.
  intros atr Ha Heq. destruct (arun_a_to_b atr Ha) as [l0 [l1 [Hsplit [H0 H1]]]].
  rewrite Heq in Hsplit. destruct l0 as [| x l0].
  - cbn in Hsplit. assert (Hw : In (0, 0, KWrite) l1) by (rewrite <- Hsplit; in_list).
    specialize (H1 _ Hw). revert H1. no_right.
  - injection Hsplit as Hx _. subst x. specialize (H0 _ (or_introl eq_refl)). revert H0.
    no_right.
Qed.

(* The same run, with VS domain 1's fill and read of P and then VS domain
   0's write of P as its accesses. *)
Theorem skip_fence_breaks_atomic_accesses : exists tr s,
  run remap skip_fence (init remap) tr s /\
  ~ exists atr, arun remap (0, 0) atr (abstract remap s) /\ aaccesses atr = accesses tr.
Proof.
  eexists. eexists. split.
  - go_fill 0 0 KWrite 0. go_ask. go_step_skipped 0 11. go_take. go_ask. go_step 1 21.
    go_fill 1 0 KRead 1. go_access 1 {| e_root := 21; e_page := 0; e_kind := KRead |}.
    go_access 0 {| e_root := 10; e_page := 0; e_kind := KWrite |}. apply run_nil.
  - intros [atr [Ha Hacc]]. exact (no_atomic_order atr Ha Hacc).
Qed.

(* ------------------------------------------------------------------ *)
(* A control hart that may write any request at any time               *)
(* ------------------------------------------------------------------ *)

(* A forged (B, 1) to VS domain 1 at boot, and its whole step: it can
   read P, which A does not give it, while VS domain 0 can still write P,
   which A to B withdraws. *)
Theorem any_request_breaks_change_order : exists s,
  reachable remap any_request s /\ ~ change_order_at remap s.
Proof.
  eexists. split.
  - split; [cbn; lia |]. eexists. go_forge 1 1 1. go_step 1 21. apply run_nil.
  - apply (order_broken remap _ 1 0 KRead 0 KWrite).
    + split; [reflexivity | right; left; exists 1; split; [cbn; lia | split; [reflexivity |]]].
      yes_right.
    + no_right.
    + split; [yes_right | no_right].
    + split; [reflexivity | right; left; exists 0; split; [cbn; lia | split; [reflexivity |]]].
      yes_right.
Qed.

(* No atomic run from (0, 0) back to (0, 0) has VS domain 1's read of P:
   it makes no change, and A does not give that read. *)
Lemma no_read_at_a : forall atr, arun remap (0, 0) atr (0, 0) ->
  aaccesses atr <> [(1, 0, KRead)].
Proof.
  intros atr Ha Heq.
  assert (Hx : In (1, 0, KRead) (aaccesses atr)) by (rewrite Heq; left; reflexivity).
  pose proof (arun_stays remap atr (0, 0) (0, 0) Ha eq_refl _ Hx) as H. revert H. no_right.
Qed.

(* The same run, then VS domain 1's fill and read of P: no change has
   started, so abstract reads (0, 0), and A does not give that read. *)
Theorem any_request_breaks_atomic_accesses : exists tr s,
  run remap any_request (init remap) tr s /\
  ~ exists atr, arun remap (0, 0) atr (abstract remap s) /\ aaccesses atr = accesses tr.
Proof.
  eexists. eexists. split.
  - go_forge 1 1 1. go_step 1 21. go_fill 1 0 KRead 1.
    go_access 1 {| e_root := 21; e_page := 0; e_kind := KRead |}. apply run_nil.
  - intros [atr [Ha Hacc]]. exact (no_read_at_a atr Ha Hacc).
Qed.

(* The forged request is outstanding at once, while no step is
   awaited. *)
Theorem any_request_breaks_one_outstanding : exists s d,
  reachable remap any_request s /\ outstanding s d /\ c_wait (s_ctl s) = false.
Proof.
  eexists. exists 1. split; [split; [cbn; lia | eexists; go_forge 1 1 1; apply run_nil] |].
  split; [cbn; discriminate | reflexivity].
Qed.

(* VS domain 0 is asked for its step of A to B, and its request is
   replaced by (B, 0), whose number it has served: it takes no step, and
   the take never becomes possible. *)
Theorem any_request_breaks_step_progress : exists s,
  reachable remap any_request s /\ c_wait (s_ctl s) = true /\ c_failed (s_ctl s) = false /\
  h_phase (s_hart s (cawaited remap (s_ctl s))) <> Failed /\
  ~ exists tr s', length tr <= 6 /\ Forall (fun l => l = LHart (cawaited remap (s_ctl s))) tr /\
    run remap any_request s tr s' /\
    (take_enabled remap s' \/
     (h_phase (s_hart s' (cawaited remap (s_ctl s))) = Failed /\
      (past_untaken_write (s_hart s (cawaited remap (s_ctl s))) \/
       slot remap (cawaited remap (s_ctl s)) (snd (cchange remap (s_ctl s))) = None))).
Proof.
  eexists. split; [split; [cbn; lia | eexists; go_ask; go_forge 0 1 0; apply run_nil] |].
  splits; [reflexivity | reflexivity | cbn; discriminate |].
  intros [tr [s' [_ [Hall [Hr Hend]]]]]. destruct tr as [| l tr].
  - inversion Hr; subst.
    destruct Hend as [[_ [_ Hrec]] | [Hf _]]; vm_compute in *; discriminate.
  - inversion Hall; subst. inversion Hr as [| s0 l0 s1 tr0 s2 Hst _]; subst.
    apply step_hart_inv in Hst as [h [Hh _]].
    refine (idle_no_hstep remap any_request _ (cset 0 0 false 0 0 false) _ _ _ _ Hh).
    vm_compute. split; [left; reflexivity | split; [reflexivity | split; [reflexivity | lia]]].
Qed.

(* A forged (B, 1) to VS domain 1 at boot, which writes a value that is
   not B's root; then VS domain 0's step of A to B, whose take is then
   possible. *)
Theorem any_request_breaks_failed_write_no_record : exists s d i n v tr s',
  reachable remap any_request s /\ h_phase (s_hart s d) = Written i n v /\
  h_hgatp (s_hart s d) <> v /\ run remap any_request s tr s' /\
  ~ (h_rec (s_hart s' d) = h_rec (s_hart s d) /\ ~ take_enabled remap s').
Proof.
  eexists. exists 1, 1, 1, 21. eexists. eexists.
  split; [split; [cbn; lia | eexists; go_forge 1 1 1; go_read 1; go_write 1 0; apply run_nil] |].
  splits; [reflexivity | cbn; discriminate | go_ask; go_step 0 11; apply run_nil |].
  intros [_ Hno]. apply Hno. unfold take_enabled. splits; reflexivity.
Qed.

(* A forged request of a state past the states page, (5, 1), to VS
   domain 1 at boot: its check refuses it, and it fails with no write. *)
Theorem any_request_breaks_hart_check_never_fails : exists s d s',
  reachable remap any_request s /\ step remap any_request s (LHart d) s' /\
  h_phase (s_hart s' d) = Failed /\ ~ untaken_write (s_hart s d).
Proof.
  eexists. exists 1. eexists.
  split; [split; [cbn; lia | eexists; go_forge 1 5 1; apply run_nil] |].
  split; [apply (st_hart _ _ _ 1); eapply hs_read_refused;
    [reflexivity | reflexivity | cbn; lia | right; reflexivity] |].
  split; [reflexivity |]. intros [i [n [v [Hp _]]]]. vm_compute in Hp. discriminate Hp.
Qed.

(* VS domain 0 is asked for its step of A to B, and its request is
   replaced by (C, 1) before its read: it serves C, and the take refuses
   C's record, which fails the control hart. *)
Theorem any_request_breaks_take_comparison_never_fails : exists s s',
  reachable remap any_request s /\ step remap any_request s LCtl s' /\
  c_failed (s_ctl s') <> c_failed (s_ctl s).
Proof.
  eexists. eexists.
  split; [split; [cbn; lia | eexists; go_ask; go_forge 0 2 1; go_step 0 12; apply run_nil] |].
  split; [eapply st_ctl; eapply cs_take_refused;
    [reflexivity | reflexivity | reflexivity | intros Heq; vm_compute in Heq; discriminate Heq] |].
  cbn. discriminate.
Qed.

(* A forged (B, 1) to VS domain 1 at boot, and its whole step: between
   changes it is in its guest with B's root, and the state reached is
   A. *)
Theorem any_request_breaks_roots_between_changes : exists s d,
  reachable remap any_request s /\ c_wait (s_ctl s) = false /\ c_step (s_ctl s) = 0 /\
  d < sc_ndom remap /\ h_phase (s_hart s d) = Guest /\
  h_hgatp (s_hart s d) <> sc_root remap (c_state (s_ctl s)) d.
Proof.
  eexists. exists 1.
  split; [split; [cbn; lia | eexists; go_forge 1 1 1; go_step 1 21; apply run_nil] |].
  splits; [reflexivity | reflexivity | cbn; lia | reflexivity | cbn; discriminate].
Qed.

(* VS domain 0 is asked for its step of A to B, the change's one
   withdrawal, which puts the control hart at A to B's point; then a
   forged request: a step of the control hart there that moves
   nothing. *)
Theorem any_request_breaks_each_change_at_one_step : exists s l s',
  reachable remap any_request s /\ step remap any_request s l s' /\
  ~ (((abstract remap s' = abstract remap s /\ ~ (l = LCtl /\ change_point remap (s_ctl s))) \/
      (l = LCtl /\ change_point remap (s_ctl s) /\
       astep remap (abstract remap s) AChange (abstract remap s'))) /\
     (c_state (s_ctl s') = c_state (s_ctl s) \/
      (l = LCtl /\ c_wait (s_ctl s) = true /\
       S (c_step (s_ctl s)) = length (csteps remap (s_ctl s))))).
Proof.
  eexists. exists LCtl. eexists.
  split; [split; [cbn; lia | eexists; go_ask; apply run_nil] |].
  split; [eapply st_ctl; apply (cs_forge _ _ _ _ _ 1 1 1); reflexivity |].
  intros [[[_ Hn] | [_ [_ Ha]]] _].
  - apply Hn. split; [reflexivity |]. vm_compute.
    splits; [reflexivity | lia | left; split; reflexivity].
  - destruct (astep_cases _ _ _ _ Ha) as [[_ Heq] | [d [p [k [Hl _]]]]];
      [vm_compute in Heq; discriminate Heq | discriminate Hl].
Qed.
