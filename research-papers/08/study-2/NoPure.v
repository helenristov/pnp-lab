(* A family-specific model. The semantics precede the abstract count recurrence.
   This file makes no claim about compilation or implementation refinement. *)
Require Import Coq.Bool.Bool Coq.Arith.PeanoNat Coq.micromega.Lia.
Module EightBitBlocks.
Inductive slot : Type := a1 | a2 | a3 | a4 | a5 | a6 | a7 | a8.
Definition blocks := nat -> slot -> bool.
Definition both (x y z : bool) : bool :=
  (x || y || z) && (negb x || negb y || negb z).

(* plus=true removes only the positive clause on positions 1,2,3. *)
Definition core (plus a b c d e : bool) : bool :=
  (plus || a || b || c) && (negb a || negb b || negb c) &&
  both a b d && both a b e && both a c d && both a c e && both a d e &&
  both b c d && both b c e && both b d e && both c d e.

Theorem core_table : forall plus a b c d e,
  core plus a b c d e =
  (plus && negb a && negb b && negb c && d && e).
Proof. intros [] [] [] [] [] []; reflexivity. Qed.

Definition gated (k:nat) (z:bool) (w:blocks) : Prop :=
  forall (i:nat) (u v:slot), i<k -> u<>v ->
    (z || negb (w i u) || w i v) = true.
Definition satisfies (k:nat) (plus a b c d e z:bool) (w:blocks) : Prop :=
  core plus a b c d e = true /\
  (negb z || d || e) = true /\ gated k z w.

Theorem minus_impossible : forall k a b c d e z w,
  ~ satisfies k false a b c d e z w.
Proof.
  intros k a b c d e z w [H _]. rewrite core_table in H. discriminate.
Qed.

Theorem plus_has_both_values : forall k z,
  satisfies k true false false false true true z (fun _ _ => false).
Proof.
  intros k z. unfold satisfies. split; [reflexivity|].
  split; [destruct z; reflexivity|].
  unfold gated. intros. destruct z; reflexivity.
Qed.

Theorem repair_switch : forall k plus a b c d e w,
  satisfies k plus a b c d e false w ->
  satisfies k plus a b c d e true w.
Proof.
  intros k plus a b c d e w [H _]. split; [exact H|].
  split.
  - rewrite core_table in H. apply andb_true_iff in H as [_ E].
    rewrite E. destruct d; reflexivity.
  - unfold gated. intros. reflexivity.
Qed.

Theorem inactive_at_true : forall k w, gated k true w.
Proof. unfold gated. intros. reflexivity. Qed.

Theorem equal_at_false : forall k w, gated k false w <->
  (forall i u v, i<k -> w i u = w i v).
Proof.
  intros k w. split.
  - intros H i u v L.
    destruct (w i u) eqn:E, (w i v) eqn:F; try reflexivity.
    + assert (N:u<>v) by (intro eq; subst v; congruence).
      specialize (H i u v L N). rewrite E,F in H. discriminate.
    + assert (N:v<>u) by (intro eq; subst v; congruence).
      specialize (H i v u L N). rewrite E,F in H. discriminate.
  - intros H i u v L _. rewrite (H i u v L). destruct (w i v); reflexivity.
Qed.

(* The relation abstracts the z=false part of the UNSAT control tree.
   The code-level derivation of the two rules is in the accompanying note. *)
Inductive visits : nat -> nat -> Prop :=
| base : visits 0 3
| two : forall r left right,
    visits r left -> visits r right -> visits (S r) (1 + left + right).

Theorem visit_exists : forall k, exists t, visits k t.
Proof.
  induction k as [|k [t IH]].
  - exists 3. constructor.
  - exists (1+t+t). apply two; exact IH.
Qed.

Theorem count : forall r t, visits r t -> t+1=4*(2^r).
Proof.
  intros r t H. induction H as [|r l h L IL R IR].
  - reflexivity.
  - rewrite Nat.pow_succ_r' . lia.
Qed.

Theorem control_nodes : forall k t,
  visits k t -> 1 + 3 + t = 4*(2^k)+3.
Proof. intros k t H. pose proof (count k t H). lia. Qed.

Print Assumptions core_table.
Print Assumptions minus_impossible.
Print Assumptions plus_has_both_values.
Print Assumptions repair_switch.
Print Assumptions inactive_at_true.
Print Assumptions equal_at_false.
Print Assumptions visit_exists.
Print Assumptions count.
Print Assumptions control_nodes.
End EightBitBlocks.
