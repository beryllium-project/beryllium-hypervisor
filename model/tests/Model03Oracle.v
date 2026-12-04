(* SPDX-License-Identifier: GPL-3.0-only *)
(*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *)

(*
 * Purpose: the model's side of Architecture Model 0.3's differential check
 * (MVP M17; planning/architecture-model-0.3.md, 4.8). Test support, and no
 * part of the model: it states no rule of the validator. For each case of
 * the generated Model03Cases.v it evaluates, by vm_compute, the model's
 * validate and derive under the MVP's bounds, and prints one list of
 * numbers in the form of model/tests/model03-harness.c's encoding: 1 and
 * the C's result code of each finding, in the model's order, for a
 * refusal; 0, the identity, the sealed frames, VS domains, authorities,
 * and channels, and the derived roots with their bindings and mappings,
 * each list with its length first, for an acceptance. The comparison is
 * model/tests/compare-model03.py's.
 *
 * The identity is computed once for each case: validate computes it when
 * it seals (validate_identity_once states that its result is the one with
 * rule 40 whole), and the evaluation then derives without the derivation's
 * check of the sealed state, which an accepted state passes
 * (validate_accepted_sealed_ok). oracle_verdict states that the result is
 * the one with validate and derive as the model defines them.
 *)

From Stdlib Require Import List NArith.
Require Import Model03List Model03Repr Model03Validate Model03Derive.
Require Import Model03Instances Model03Cases.
Import ListNotations.
Local Open Scope N_scope.

(** The C's result code (enum be_check_result) of each finding: the
    finding's constructor is named by it. *)
Definition finding_code (f : finding) : N :=
  match f with
  | FIncomplete => 3 | FUnsupported => 4 | FDirectAuthority => 5
  | FDuplicateResource => 6 | FOverlappingResource => 7
  | FInventoryClosure => 8 | FPrivateOwner => 9 | FExcludedMapping => 10
  | FUndeclaredMapping => 11 | FExcessRights => 12
  | FUndeclaredShared => 13 | FChannelRights => 14 | FBinding => 15
  | FIntegrity => 16
  end.

(** Each record's fields, in its C structure's order. *)
Definition enc_frame (f : frame) : list N :=
  [fr_id f; Binding.extent_base (fr_extent f);
   Binding.extent_size (fr_extent f); class_code (fr_class f);
   owner_mask (fr_owner f)].

Definition enc_domain (d : vsdomain) : list N :=
  [vd_id d; vd_vcpu d; vd_root_id d; vd_root_frame d; vd_vmid d;
   vd_stack_frame d; vd_saved_id d; vd_saved_frame d; vd_hart d;
   vd_console d].

Definition enc_authority (a : authority) : list N :=
  [au_domain a; au_gpa a; au_frame a; au_rights a].

Definition enc_channel (c : channel) : list N :=
  [ch_id c; ch_source c; ch_target c; ch_frame c; ch_source_rights c;
   ch_target_rights c].

Definition enc_list {A : Type} (f : A -> list N) (l : list A) : list N :=
  len l :: flat_map f l.

Definition enc_root (r : root_image) : list N :=
  [ri_root_id r; ri_root_frame r; ri_domain r; ri_vcpu r; ri_vmid r;
   ri_stack_frame r; ri_saved_id r; ri_saved_frame r; ri_hart r;
   ri_console r] ++
  enc_list (fun m => [mp_gpa m; mp_frame m; mp_rights m]) (ri_mappings r).

Definition enc_derived (s : sealed) (e : enforcement) : list N :=
  s_identity s :: enc_list enc_frame (s_frames s) ++
  enc_list enc_domain (s_domains s) ++
  enc_list enc_authority (s_authorities s) ++
  enc_list enc_channel (s_channels s) ++ enc_list enc_root (en_roots e).

(** The verdict, with validate and derive as the model defines them. A
    derivation that gives nothing (a root with more mappings than the
    bound) is the C's INCOMPLETE, as Model03Derive.v's derive says. *)
Definition verdict (b : bounds) (inv : inventory) (p : proposal)
  : list N :=
  match validate b inv p with
  | Refused fs => 1 :: map finding_code fs
  | Accepted s =>
      match derive b s with
      | Some e => 0 :: enc_derived s e
      | None => [1; finding_code FIncomplete]
      end
  end.

(** derive, but for its check of the sealed state. *)
Definition derive_accepted (b : bounds) (s : sealed) : option enforcement :=
  let roots := map (root_of s) (s_domains s) in
  if forallb (fun r => len (ri_mappings r) <=? b_max_mappings b) roots
  then Some (mk_enforcement (s_identity s) roots) else None.

(** The verdict, the identity computed once. *)
Definition oracle (b : bounds) (inv : inventory) (p : proposal)
  : list N :=
  match validate b inv p with
  | Refused fs => 1 :: map finding_code fs
  | Accepted s =>
      match derive_accepted b s with
      | Some e => 0 :: enc_derived s e
      | None => [1; finding_code FIncomplete]
      end
  end.

Theorem oracle_verdict :
  forall b inv p, oracle b inv p = verdict b inv p.
Proof.
  intros b inv p; unfold oracle, verdict.
  destruct (validate b inv p) as [s|fs] eqn:E; [|reflexivity].
  unfold derive; rewrite (validate_accepted_sealed_ok b inv p s E).
  reflexivity.
Qed.

(** Each case's index and the model's encoding, by computation. *)
Eval vm_compute in
  map (fun c => (fst c, oracle mvp_bounds (fst (snd c)) (snd (snd c))))
    model03_cases.
