(* File front/Binary.v *)
Module GraphProof.
(* Paper 07, Section 2. The row relation is on signed literals. A unit
   is the diagonal pair (p,p). The empty row is a separate flag.
   All graph and coverage contracts are explicit theorem parameters. *)
(* Strict order on natural component indices, using only Init. *)
Fixpoint lower (x y : nat) : bool :=
  match x,y with
  | O,O => false
  | O,S _ => true
  | S _,O => false
  | S a,S b => lower a b
  end.

Lemma lt_then_le : forall x y z, lower x y = true ->
  lower z y = false -> lower x z = true.
Proof.
  induction x as [|x ih]; intros [|y] [|z] h k; simpl in *;
    try discriminate; try reflexivity. exact (ih y z h k).
Qed.
Lemma le_then_lt : forall x y z, lower y x = false ->
  lower y z = true -> lower x z = true.
Proof.
  induction x as [|x ih]; intros [|y] [|z] h k; simpl in *;
    try discriminate; try reflexivity. exact (ih y z h k).
Qed.
Lemma compare_total : forall x y, lower x y = true \/ x=y \/ lower y x = true.
Proof.
  induction x as [|x ih]; intros [|y]; simpl.
  - right. left. reflexivity.
  - left. reflexivity.
  - right. right. reflexivity.
  - destruct (ih y) as [l|[e|g]].
    + left. exact l.
    + right. left. rewrite e. reflexivity.
    + right. right. exact g.
Qed.
Lemma compare_reverse : forall x y, lower x y = true -> lower y x = false.
Proof.
  induction x as [|x ih]; intros [|y] h; simpl in *;
    try discriminate; try reflexivity. exact (ih y h).
Qed.

Section Binary.
Variable V : Type.
Inductive literal : Type := Pos : V -> literal | Neg : V -> literal.
Definition flip (l : literal) :=
  match l with Pos i => Neg i | Neg i => Pos i end.
Definition bit (w : V -> bool) (l : literal) :=
  match l with Pos i => w i | Neg i => negb (w i) end.
Lemma flipped : forall w l, bit w (flip l) = negb (bit w l).
Proof. intros w [i|i]; simpl; destruct (w i); reflexivity. Qed.

Variable row : literal -> literal -> Prop.
Variable empty : bool.
Definition holds (w : V -> bool) p q :=
  bit w p = true \/ bit w q = true.
Definition base (w : V -> bool) :=
  empty = false /\ forall p q, row p q -> holds w p q.

Inductive edge : literal -> literal -> Prop :=
| forward : forall p q, row p q -> edge (flip p) q
| backward : forall p q, row p q -> edge (flip q) p.
Inductive path : literal -> literal -> Prop :=
| here : forall p, path p p
| step : forall p q r, path p q -> edge q r -> path p r.

Lemma edge_true : forall w, base w -> forall p q, edge p q ->
  bit w p = true -> bit w q = true.
Proof.
  intros w [_ models] p q e.
  destruct e as [x y h |x y h]; rewrite flipped; intro u;
    destruct (models x y h) as [a |b].
  - rewrite a in u. discriminate.
  - exact b.
  - exact a.
  - rewrite b in u. discriminate.
Qed.
Lemma path_true : forall w, base w -> forall p q, path p q ->
  bit w p = true -> bit w q = true.
Proof.
  intros w hw p q h. induction h as [x|x y z h ih e].
  - exact (fun hx => hx).
  - intro hx. exact (edge_true w hw y z e (ih hx)).
Qed.

Variable rank : literal -> nat.
Definition no_conflict := forall i, rank (Pos i) <> rank (Neg i).
Definition key (i:V) := lower (rank (Neg i)) (rank (Pos i)).
Hypothesis order : forall p q, edge p q -> lower (rank q) (rank p) = false.
Hypothesis mutually_reachable : forall p q, rank p = rank q -> path p q.

Theorem base_forbids_conflict : forall w, base w -> no_conflict.
Proof.
  intros w hw i eq.
  pose proof (path_true w hw _ _ (mutually_reachable _ _ eq)) as pn.
  pose proof (path_true w hw _ _ (mutually_reachable _ _ (eq_sym eq))) as np.
  simpl in pn,np. destruct (w i).
  - specialize (pn eq_refl). discriminate.
  - specialize (np eq_refl). discriminate.
Qed.

Lemma polarity : forall l, lower (rank (flip l)) (rank l) = true -> bit key l = true.
Proof.
  intros [i|i] h; simpl in *; unfold key.
  - exact h.
  - rewrite (compare_reverse _ _ h). reflexivity.
Qed.

Theorem order_gives_model : empty = false -> no_conflict -> base key.
Proof.
  intros he nc. split. exact he.
  intros p q hp.
  destruct (compare_total (rank (flip p)) (rank p)) as [lt|[eq|gt]].
  - left. exact (polarity p lt).
  - exfalso. destruct p as [i|i]; simpl in eq.
    + exact (nc i (eq_sym eq)).
    + exact (nc i eq).
  - right. apply polarity.
    exact (le_then_lt _ _ _ (order _ _ (backward p q hp))
      (lt_then_le _ _ _ gt (order _ _ (forward p q hp)))).
Qed.

Theorem base_equivalence :
  (exists w, base w) <-> (empty = false /\ no_conflict).
Proof.
  split.
  - intros [w hw]. split. exact (proj1 hw). exact (base_forbids_conflict w hw).
  - intros [he nc]. exists key. exact (order_gives_model he nc).
Qed.

(* A triple can be recorded in any permutation of its signed literals. *)
Variable short : literal -> literal -> Prop.
Variable triple : literal -> literal -> literal -> Prop.
Hypothesis copy_short : forall p q, short p q -> row p q.
Hypothesis parents : forall p q, row p q -> short p q \/
  exists z, triple p q z /\ triple p q (flip z).
Definition input (w:V -> bool) :=
  empty = false /\ (forall p q, short p q -> holds w p q) /\
  (forall p q r, triple p q r -> holds w p q \/ bit w r = true).
Definition query p q r (w:V -> bool) :=
  base w /\ bit w p = false /\ bit w q = false /\ bit w r = false.
Definition direct p q r := row p q \/ row p r \/ row q r.
Definition coverage :=
  forall p q r, triple p q r ->
    direct p q r \/ ~ (exists w, query p q r w).

Theorem input_implies_base : forall w, input w -> base w.
Proof.
  intros w [he [small big]]. split. exact he.
  intros p q h. destruct (parents p q h) as [copy|[z [left right]]].
  - exact (small p q copy).
  - destruct (big p q z left) as [yes|tz]. exact yes.
    destruct (big p q (flip z) right) as [yes|fz]. exact yes.
    rewrite flipped, tz in fz. discriminate.
Qed.

Theorem coverage_iff : coverage <-> forall w, base w <-> input w.
Proof.
  split.
  - intros checks w. split.
    + intros [he all]. split. exact he. split.
      * intros p q s. exact (all p q (copy_short p q s)).
      * intros p q r t. destruct (checks p q r t) as [[pq|[pr|qr]]|no].
        -- left. exact (all p q pq).
        -- destruct (all p r pr) as [hp|hr].
           ++ left. left. exact hp.
           ++ right. exact hr.
        -- destruct (all q r qr) as [hq|hr].
           ++ left. right. exact hq.
           ++ right. exact hr.
        -- destruct (bit w r) eqn:br. right. reflexivity.
           destruct (bit w p) eqn:bp. left. left. exact bp.
           destruct (bit w q) eqn:bq. left. right. exact bq.
           exfalso. apply no. exists w. unfold query.
           split. split. exact he. exact all. split. exact bp. split. exact bq. exact br.
    + apply input_implies_base.
  - intros eq p q r t. right. intros [w [b [fp [fq fr]]]].
    destruct (proj1 (eq w) b) as [_ [_ triples]].
    destruct (triples p q r t) as [[hp|hq]|hr].
    + rewrite fp in hp. discriminate.
    + rewrite fq in hq. discriminate.
    + rewrite fr in hr. discriminate.
Qed.

Theorem certified_sat : empty = false -> no_conflict -> coverage -> input key.
Proof.
  intros he nc h. apply (proj1 (proj1 coverage_iff h key)).
  exact (order_gives_model he nc).
Qed.

Theorem certified_unsat :
  empty = true \/ (exists i, rank (Pos i) = rank (Neg i)) ->
  ~ (exists w, input w).
Proof.
  intros reason [w fw]. pose proof (input_implies_base w fw) as bw.
  destruct reason as [e|[i eq]].
  - destruct bw as [he _]. rewrite e in he. discriminate.
  - exact (base_forbids_conflict w bw i eq).
Qed.
End Binary.
Print Assumptions base_equivalence.
Print Assumptions coverage_iff.
Print Assumptions certified_sat.
Print Assumptions certified_unsat.

End GraphProof.

(* File propagation/Extension.v *)
Require Import Coq.Arith.PeanoNat.
Module ExtendProof.
(* Paper 07, Section 4. Logical state changes within extend.
   No rank policy or decision procedure is defined in this file. *)

Definition Word := nat -> bool.
Definition State := nat -> option bool.
Definition Fits (s:State) (x:Word) :=
  forall i b, s i = Some b -> x i = b.
Definition Compatible (s d:State) :=
  forall i a b, s i = Some a -> d i = Some b -> a = b.
Definition Merge (s d:State) : State :=
  fun i => match d i with Some b => Some b | None => s i end.
Definition SetBit (s:State) (i:nat) (b:bool) : State :=
  fun j => if Nat.eq_dec j i then Some b else s j.

Lemma fits_compatible : forall s d x, Fits s x -> Fits d x -> Compatible s d.
Proof.
  intros s d x A B j a b H G. rewrite <- (A j a H), <- (B j b G).
  reflexivity.
Qed.

Lemma fits_merge : forall s d x, Compatible s d ->
  (Fits (Merge s d) x <-> Fits s x /\ Fits d x).
Proof.
  intros s d x C. unfold Fits, Merge. split.
  - intro A. split.
    + intros i a H. destruct (d i) as [b|] eqn:G.
      * rewrite (C i a b H G). apply A. rewrite G. reflexivity.
      * apply A. rewrite G. exact H.
    + intros i b G. apply A. rewrite G. reflexivity.
  - intros [A B] i a H. destruct (d i) as [b|] eqn:G.
    + apply B. rewrite G. exact H.
    + apply A. exact H.
Qed.

Lemma fits_bit : forall s i b x, s i = None ->
  (Fits (SetBit s i b) x <-> Fits s x /\ x i = b).
Proof.
  intros s i b x N. unfold Fits, SetBit. split.
  - intro A. split.
    + intros j a H. destruct (Nat.eq_dec j i) as [E|E].
      * subst j. rewrite N in H. discriminate.
      * apply A. destruct (Nat.eq_dec j i) as [K|K].
        -- contradiction.
        -- exact H.
    + apply A. destruct (Nat.eq_dec i i) as [E|E].
      * reflexivity.
      * contradiction.
  - intros [A B] j a H. destruct (Nat.eq_dec j i) as [E|E].
    + subst j. rewrite B. injection H. trivial.
    + apply A. exact H.
Qed.

(* Polynomial expressions here are only degree-one Boolean forms. *)
Definition Sum (u v:Word) : Word := fun i => xorb (u i) (v i).
Definition Stored (s:State) : Word :=
  fun i => match s i with Some b => b | None => false end.
Definition Remaining (s:State) (a:Word) : Word :=
  fun i => match s i with Some _ => false | None => a i end.
Fixpoint Dot (n:nat) (a x:Word) : bool :=
  match n with
  | 0 => false
  | S k => xorb (Dot k a x) (andb (a k) (x k))
  end.

Lemma dot_sum : forall n a b x,
  Dot n (Sum a b) x = xorb (Dot n a x) (Dot n b x).
Proof.
  induction n as [|n IH]; intros a b x.
  - reflexivity.
  - simpl. rewrite IH. unfold Sum.
    destruct (Dot n a x), (Dot n b x), (a n), (b n), (x n); reflexivity.
Qed.

Lemma dot_substitute : forall n s a x, Fits s x ->
  Dot n (Remaining s a) x = xorb (Dot n a x) (Dot n a (Stored s)).
Proof.
  induction n as [|n IH]; intros s a x H.
  - reflexivity.
  - simpl. rewrite (IH s a x H).
    destruct (Dot n a x), (Dot n a (Stored s));
      unfold Stored, Remaining; destruct (s n) as [b|] eqn:E.
    all: try rewrite (H n b E).
    all: try destruct b.
    all: destruct (a n), (x n); reflexivity.
Qed.

Lemma dot_zero : forall n a x, (forall i, a i = false) -> Dot n a x = false.
Proof.
  induction n as [|n IH]; intros a x H.
  - reflexivity.
  - simpl. rewrite (IH a x H), (H n). reflexivity.
Qed.

Lemma dot_singleton : forall n i a x, i < n -> a i = true ->
  (forall j, j <> i -> a j = false) -> Dot n a x = x i.
Proof.
  induction n as [|n IH]; intros i a x L T Z.
  - destruct (Nat.nlt_0_r i L).
  - simpl. destruct (Nat.eq_dec n i) as [E|E].
    + subst i. rewrite T.
      assert (D : forall k, k <= n -> Dot k a x = false).
      { induction k as [|k IK]; intro H.
        - reflexivity.
        - simpl. rewrite (IK (Nat.le_trans k (S k) n (Nat.le_succ_diag_r k) H)).
          rewrite (Z k (Nat.lt_neq k n H)). reflexivity. }
      rewrite (D n (Nat.le_refl n)). destruct (x n); reflexivity.
    + rewrite (Z n E). rewrite (IH i a x).
      * destruct (x i); reflexivity.
      * apply (proj1 (Nat.lt_succ_r i n)) in L. destruct (Nat.lt_eq_cases i n) as [H _].
        destruct (H L) as [G|G].
        -- exact G.
        -- symmetry in G. contradiction.
      * exact T.
      * exact Z.
Qed.

Section WithinRoot.
Variable n : nat.
Variable F : Word -> Prop.
Definition Model (s:State) (x:Word) := F x /\ Fits s x.
Definition Holds (m bad x:Word) :=
  exists i, m i = true /\ x i <> bad i.

(* Input rows must already be justified under the active commitments. *)
Inductive Row (s:State) : Word -> bool -> Prop :=
| Given : forall a b, (forall x, Model s x -> Dot n a x = b) -> Row s a b
| Restrict : forall a b, Row s a b ->
    Row s (Remaining s a) (xorb b (Dot n a (Stored s)))
| Combine : forall a b u v, Row s a b -> Row s u v ->
    Row s (Sum a u) (xorb b v).

Lemma row_sound : forall s a b, Row s a b ->
  forall x, Model s x -> Dot n a x = b.
Proof.
  intros s a b D. induction D as [a b Base|a b D IH|a b u v A IA B IB];
    intros x H.
  - exact (Base x H).
  - rewrite (dot_substitute n s a x (proj2 H)), (IH x H). reflexivity.
  - rewrite dot_sum, (IA x H), (IB x H). reflexivity.
Qed.

Inductive Force (s:State) (i:nat) : bool -> Prop :=
| UnitClause : forall m bad, (forall x, Model s x -> Holds m bad x) ->
    m i = true -> (forall j, m j = true -> j <> i -> s j = Some (bad j)) ->
    Force s i (negb (bad i))
| UnitRow : forall a b, Row s a b -> i < n -> a i = true ->
    (forall j, j <> i -> a j = false) -> Force s i b.

Lemma force_sound : forall s i b, Force s i b ->
  forall x, Model s x -> x i = b.
Proof.
  intros s i b T x H. destruct T as [m bad A B C|a b D L T Z].
  - destruct (A x H) as [j [J N]].
    destruct (Nat.eq_dec j i) as [E|E].
    + subst j. destruct (x i), (bad i); simpl; try reflexivity.
      all: exfalso; apply N; reflexivity.
    + exfalso. apply N. exact ((proj2 H) j (bad j) (C j J E)).
  - rewrite <- (dot_singleton n i a x L T Z). exact (row_sound s a b D x H).
Qed.

Inductive Dead (s:State) : Prop :=
| FalseClause : forall m bad, (forall x, Model s x -> Holds m bad x) ->
    (forall j, m j = true -> s j = Some (bad j)) -> Dead s
| FalseRow : forall a, Row s a true -> (forall j, a j = false) -> Dead s.

Lemma dead_sound : forall s, Dead s -> forall x, Model s x -> False.
Proof.
  intros s D x H. destruct D as [m bad A B|a R Z].
  - destruct (A x H) as [j [J N]]. apply N.
    exact ((proj2 H) j (bad j) (B j J)).
  - pose proof (row_sound s a true R x H) as T.
    rewrite (dot_zero n a x Z) in T. discriminate.
Qed.

(* Finite assignment traces. Scans with no new bit are omitted. A batch
   is represented in any order by separate writes of its fresh bits. *)
Inductive Propagates : State -> option State -> Prop :=
| ReturnState : forall s, Propagates s (Some s)
| DetectedConflict : forall s, Dead s -> Propagates s None
| WriteBit : forall s i b out, s i = None -> Force s i b ->
    Propagates (SetBit s i b) out -> Propagates s out.

Definition Accepts (out:option State) (x:Word) :=
  match out with Some t => Model t x | None => False end.

Theorem propagation_exact : forall s out, Propagates s out ->
  forall x, Accepts out x <-> Model s x.
Proof.
  intros s out D. induction D as [s|s G|s i b r N T D IH]; intro x.
  - simpl. split; trivial.
  - simpl. split.
    + intro H. contradiction.
    + exact (dead_sound s G x).
  - rewrite IH. unfold Model at 1. rewrite (fits_bit s i b x N).
    split.
    + intros [H [A B]]. split; assumption.
    + intro M. split.
      * exact (proj1 M).
      * split.
        -- exact (proj2 M).
        -- exact (force_sound s i b T x M).
Qed.

Inductive Extends (s d:State) : option State -> Prop :=
| BadRequest : ~ Compatible s d -> Extends s d None
| GoodRequest : forall out, Compatible s d -> Propagates (Merge s d) out ->
    Extends s d out.

Theorem extension_exact : forall s d out, Extends s d out ->
  forall x, Accepts out x <-> F x /\ Fits s x /\ Fits d x.
Proof.
  intros s d out E x. destruct E as [C|r C P].
  - simpl. split.
    + intro H. contradiction.
    + intros [H [A B]]. apply C. exact (fits_compatible s d x A B).
  - rewrite (propagation_exact (Merge s d) r P x). unfold Model.
    rewrite (fits_merge s d x C). split; trivial.
Qed.
End WithinRoot.

Print Assumptions row_sound.
Print Assumptions force_sound.
Print Assumptions dead_sound.
Print Assumptions propagation_exact.
Print Assumptions extension_exact.

End ExtendProof.

(* File repair/Repair.v *)
(* LockLab 07.  Semantic proof for guarded repairs, using only Coq Init.
   A rejected or unfinished proof attempt has no certificate constructor.
   Verification of C++ certificate construction is a separate obligation. *)
Module LockLabRepair.
Section Verify.
Variable W C : Type.
Variable holds : C -> W -> bool.
Variable formula : list C.

Fixpoint satisfies (cs : list C) (x : W) : Prop :=
  match cs with
  | nil => True
  | cons c rest => holds c x = true /\ satisfies rest x
  end.

Definition model (x : W) := satisfies formula x.
Definition feasible (P : W -> Prop) := exists x, model x /\ P x.
Definition restrict (P : W -> Prop) (g : W -> bool) (b : bool) :=
  fun x => P x /\ g x = b.

(* Abstract positive evidence from refute. A terminal conflict requires
   semantic justification. A split must cover both values of its read. *)
Inductive refuted : (W -> Prop) -> Prop :=
| conflict : forall Q : W -> Prop, (forall x, Q x -> False) -> refuted Q
| divide : forall (Q : W -> Prop) (g : W -> bool),
    refuted (restrict Q g false) -> refuted (restrict Q g true) -> refuted Q.

Lemma refutation_sound :
  forall Q, refuted Q -> forall x, Q x -> False.
Proof.
  intros Q cert. induction cert as [Q h | Q g a ia b ib].
  - exact h.
  - intros x hx. destruct (g x) eqn:e.
    + apply (ib x). split. exact hx. exact e.
    + apply (ia x). split. exact hx. exact e.
Qed.

(* For each clause, every output failure must trigger the tested predicate.
   Skips can use a constantly false test, provided the implication is proved. *)
Fixpoint exclusions (cs : list C) (S : W -> Prop)
                    (move : W -> W) (test : C -> W -> Prop) : Prop :=
  match cs with
  | nil => True
  | cons c rest =>
    (forall x, S x -> holds c (move x) = false -> test c x) /\
    refuted (fun x => S x /\ test c x) /\
    exclusions rest S move test
  end.

Lemma clauses_survive :
  forall cs S move test, exclusions cs S move test ->
  forall x, S x -> satisfies cs (move x).
Proof.
  induction cs as [| c rest ih].
  - intros. exact I.
  - intros S move test h x hx. simpl in h. destruct h as [pre [ruled more]].
    simpl. split.
    + destruct (holds c (move x)) eqn:e.
      * reflexivity.
      * exfalso. apply (refutation_sound _ ruled x).
        split. exact hx. exact (pre x hx e).
    + exact (ih S move test more x hx).
Qed.

(* P records all retained root bits and any guards already read.
   t states the preferred target condition, including its requested polarity. *)
Definition source (P : W -> Prop) (t : W -> bool) :=
  fun x => model x /\ P x /\ t x = false.
Definition dest (P : W -> Prop) (t : W -> bool) :=
  fun x => model x /\ P x /\ t x = true.

Inductive tree : Type :=
| empty : tree
| leaf : (W -> W) -> (C -> W -> Prop) -> tree
| guard : (W -> bool) -> tree -> tree -> tree.

Fixpoint image (u : tree) (x : W) : W :=
  match u with
  | empty => x
  | leaf move _ => move x
  | guard g lo hi => if g x then image hi x else image lo x
  end.

Fixpoint checked (u : tree) (P : W -> Prop) (t : W -> bool) : Prop :=
  match u with
  | empty => refuted (source P t)
  | leaf move test =>
    (forall x, source P t x -> P (move x) /\ t (move x) = true) /\
    exclusions formula (source P t) move test
  | guard g lo hi =>
    checked lo (restrict P g false) t /\ checked hi (restrict P g true) t
  end.

Theorem guarded_images :
  forall u P t, checked u P t ->
  forall x, source P t x -> dest P t (image u x).
Proof.
  induction u as [| move test | g lo ihlo hi ihhi].
  - intros P t h x hx. simpl in h. exfalso. exact (refutation_sound _ h x hx).
  - intros P t h x hx. simpl in h. destruct h as [keep safe].
    split.
    + exact (clauses_survive _ _ _ _ safe x hx).
    + exact (keep x hx).
  - intros P t h x hx. simpl in h. destruct h as [lc hc].
    destruct hx as [mx [px tx]]. simpl. destruct (g x) eqn:e.
    + assert (hs : source (restrict P g true) t x).
      { split. exact mx. split. split. exact px. exact e. exact tx. }
      destruct (ihhi _ _ hc x hs) as [m [[p saved] d]].
      split. exact m. split. exact p. exact d.
    + assert (ls : source (restrict P g false) t x).
      { split. exact mx. split. split. exact px. exact e. exact tx. }
      destruct (ihlo _ _ lc x ls) as [m [[p saved] d]].
      split. exact m. split. exact p. exact d.
Qed.

(* A successful propagated destination has exactly the models of the
   retained root satisfying the preferred target. This is the extend contract. *)
Definition after_target (P : W -> Prop) (t : W -> bool) (D : W -> Prop) :=
  forall x, model x -> (D x <-> P x /\ t x = true).

Theorem commit_preserves_existence :
  forall u P t D, checked u P t -> after_target P t D ->
  (feasible P <-> feasible D).
Proof.
  intros u P t D certificate propagated. split.
  - intros [x [mx px]]. destruct (t x) eqn:e.
    + exists x. split. exact mx. apply (proj2 (propagated x mx)).
      split. exact px. exact e.
    + assert (s : source P t x).
      { split. exact mx. split. exact px. exact e. }
      destruct (guarded_images u P t certificate x s) as [m d].
      exists (image u x). split. exact m.
      apply (proj2 (propagated _ m)). exact d.
  - intros [x [mx dx]]. exists x. split. exact mx.
    exact (proj1 (proj1 (propagated x mx) dx)).
Qed.

(* A finite sequence can change targets, guard trees and propagated states. *)
Inductive commitments : (W -> Prop) -> (W -> Prop) -> Prop :=
| stay : forall P, commitments P P
| step : forall P t D R u, checked u P t -> after_target P t D ->
    commitments D R -> commitments P R.

Theorem chain_preserves_existence :
  forall P R, commitments P R -> (feasible P <-> feasible R).
Proof.
  intros P R h. induction h as [P | P t D R u cert ext tail ih].
  - split. intro a. exact a. intro a. exact a.
  - destruct (commit_preserves_existence u P t D cert ext) as [f b].
    destruct ih as [forward back]. split.
    + intro a. exact (forward (f a)).
    + intro a. exact (b (back a)).
Qed.

End Verify.

Print Assumptions refutation_sound.
Print Assumptions clauses_survive.
Print Assumptions guarded_images.
Print Assumptions commit_preserves_existence.
Print Assumptions chain_preserves_existence.
End LockLabRepair.

(* File rewrite/Rewrite.v *)
(* Replay of the mathematical rewrite and expand contracts in Native.
   All hypotheses are explicit in the types below. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module NativeRewrite.

Definition Lit := (nat * bool)%type.
Definition Key := nat -> bool.
Definition Rep := nat -> Lit.
Definition Row := list Lit.
Definition Formula := list Row.
Definition opp (x : Lit) : Lit := (fst x, negb (snd x)).
Definition value (k : Key) (x : Lit) := xorb (k (fst x)) (snd x).
Definition holds (k : Key) (c : Row) := exists x, In x c /\ value k x = true.
Definition models (k : Key) (f : Formula) := forall c, In c f -> holds k c.
Definition sat (f : Formula) := exists k, models k f.

Definition eqLit (x y : Lit) : {x=y}+{x<>y}.
Proof. decide equality; [apply bool_dec | apply Nat.eq_dec]. Defined.

(* Reversal makes nodup retain the first occurrence, as in dict.fromkeys. *)
Definition unique (c : Row) := rev (nodup eqLit (rev c)).
Definition opposite_present (c : Row) (x : Lit) :=
  if in_dec eqLit (opp x) c then true else false.
Definition keep (c : Row) := negb (existsb (opposite_present c) c).
Definition replace (r : Rep) (x : Lit) : Lit :=
  (fst (r (fst x)), xorb (snd (r (fst x))) (snd x)).
Definition expand (r : Rep) (k : Key) : Key := fun i => value k (r i).
Definition rewrite (r : Rep) (f : Formula) :=
  filter keep (map (fun c => unique (map (replace r) c)) f).

Lemma opp_value k x : value k (opp x) = negb (value k x).
Proof. destruct x as [i s]. unfold value, opp. simpl. destruct (k i),s; reflexivity. Qed.

Lemma unique_in c x : In x (unique c) <-> In x c.
Proof. unfold unique. rewrite <- in_rev, nodup_In, <- in_rev. split; auto. Qed.

Lemma dropped k c : keep c = false -> holds k c.
Proof.
  unfold keep. rewrite negb_false_iff, existsb_exists.
  intros [x [Hx Hopp]]. unfold opposite_present in Hopp.
  destruct (in_dec eqLit (opp x) c) as [Ho|Ho]; [ | discriminate].
  destruct (value k x) eqn:E.
  - exists x. split; assumption.
  - exists (opp x). split. exact Ho. rewrite opp_value, E. reflexivity.
Qed.

Lemma map_value r k x : value k (replace r x) = value (expand r k) x.
Proof.
  destruct x as [i s]. unfold value, expand, replace. simpl.
  unfold value. destruct (r i) as [j b]. simpl.
  destruct (k j),b,s; reflexivity.
Qed.

Lemma map_row r k c :
  holds k (unique (map (replace r) c)) <-> holds (expand r k) c.
Proof.
  split.
  - intros [a [Ha E]]. rewrite unique_in in Ha. apply in_map_iff in Ha.
    destruct Ha as [x [<- Hx]]. exists x. split. exact Hx. rewrite <- map_value. exact E.
  - intros [x [Hx E]]. exists (replace r x). split.
    + rewrite unique_in. apply in_map. exact Hx.
    + rewrite map_value. exact E.
Qed.

(* No graph or solver assumptions are needed in the expansion direction. *)
Theorem expansion_identity r f k :
  models k (rewrite r f) <-> models (expand r k) f.
Proof.
  split.
  - intros H c Hc. apply map_row.
    destruct (keep (unique (map (replace r) c))) eqn:E.
    + apply H. unfold rewrite. apply filter_In. split.
      * apply in_map_iff. exists c. split. reflexivity. exact Hc.
      * exact E.
    + apply dropped. exact E.
  - intros H c Hc. unfold rewrite in Hc. apply filter_In in Hc.
    destruct Hc as [Hc _]. apply in_map_iff in Hc. destruct Hc as [d [<- Hd]].
    apply map_row. exact (H d Hd).
Qed.
Print Assumptions expansion_identity.

(* The binary fact may be copied from a short clause or obtained by
   eliminating a pivot with both signs. Row order is immaterial here. *)
Definition binary (f : Formula) (a b : Lit) :=
  forall k, models k f -> value k a = true \/ value k b = true.

Lemma copied f a b : In [a;b] f -> binary f a b.
Proof.
  intros H k Hk. destruct (Hk _ H) as [x [[E|[E|E]] V]].
  - subst x. left. assumption.
  - subst x. right. assumption.
  - contradiction.
Qed.

Lemma triple f k a b z :
  models k f -> In [a;b;z] f ->
  value k a = true \/ value k b = true \/ value k z = true.
Proof.
  intros Hk H. destruct (Hk _ H) as [x [[E|[E|[E|E]]] V]].
  - subst x. left. assumption.
  - subst x. right. left. assumption.
  - subst x. right. right. assumption.
  - contradiction.
Qed.

Lemma resolved f a b z : In [a;b;z] f -> In [a;b;opp z] f -> binary f a b.
Proof.
  intros H J k Hk.
  destruct (triple f k a b z Hk H) as [A|[B|C]]; [left; exact A|right; exact B|].
  destruct (triple f k a b (opp z) Hk J) as [A|[B|D]]; [left; exact A|right; exact B|].
  rewrite opp_value, C in D. discriminate.
Qed.

Definition edge (f : Formula) (i j : nat) (d : bool) :=
  exists s t, binary f (i,s) (j,t) /\ binary f (i,negb s) (j,negb t)
              /\ d = negb (xorb s t).

Lemma edge_sound f k i j d : models k f -> edge f i j d ->
                             k j = xorb (k i) d.
Proof.
  intros Hk [s [t [A [B E]]]]. subst d.
  specialize (A k Hk). specialize (B k Hk).
  unfold value in A, B. simpl in A, B.
  destruct (k i), (k j), s, t; simpl in *; intuition discriminate.
Qed.

Inductive path (f : Formula) (root : nat) : nat -> bool -> Prop :=
| at_root : path f root root false
| step : forall i j s d, path f root i s -> edge f i j d ->
                          path f root j (xorb s d).

Lemma path_sound f root i s : path f root i s ->
  forall k, models k f -> k i = xorb (k root) s.
Proof.
  intro P. induction P as [|i j s d P IH H]; intros k Hk.
  - destruct (k root); reflexivity.
  - rewrite (edge_sound f k i j d Hk H), (IH k Hk).
    destruct (k root),s,d; reflexivity.
Qed.

(* Inconsistent signs refer to two paths from the SAME component root. *)
Theorem conflicting_paths f root i s t :
  path f root i s -> path f root i t -> s <> t -> ~ sat f.
Proof.
  intros P Q H [k Hk].
  pose proof (path_sound f root i s P k Hk) as A.
  pose proof (path_sound f root i t Q k Hk) as B.
  rewrite A in B. apply H.
  destruct (k root),s,t; try reflexivity; discriminate.
Qed.

(* Only occurring variables need a path witness. *)
Definition justified (f : Formula) (r : Rep) :=
  forall c x, In c f -> In x c ->
     path f (fst (r (fst x))) (fst x) (snd (r (fst x))).

Theorem original_projects f r : justified f r ->
  forall k, models k f -> models k (rewrite r f).
Proof.
  intros H k Hk. apply (proj2 (expansion_identity r f k)).
  intros c Hc. destruct (Hk c Hc) as [x [Hx V]].
  exists x. split. exact Hx.
  pose proof (path_sound _ _ _ _ (H c x Hc Hx) k Hk) as E.
  change (k (fst x) = expand r k (fst x)) in E.
  unfold value in V. rewrite E in V. exact V.
Qed.

Theorem rewrite_correct f r : justified f r -> (sat (rewrite r f) <-> sat f).
Proof.
  intro H. split.
  - intros [k Hk]. exists (expand r k). exact (proj1 (expansion_identity r f k) Hk).
  - intros [k Hk]. exists k. exact (original_projects f r H k Hk).
Qed.

Print Assumptions copied.
Print Assumptions resolved.
Print Assumptions edge_sound.
Print Assumptions path_sound.
Print Assumptions conflicting_paths.
Print Assumptions original_projects.
Print Assumptions rewrite_correct.
End NativeRewrite.

(* File search/Search.v *)
(* LockLab 07. Proof of the abstract control law, not a code extraction.
   An action describes one existing iteration including trials.
   Clock is only a logical bound on nesting of steps in this semantics.
   Aux is threaded through failed subtrees, as with the C++ repair fuel. *)
Require Import Coq.Arith.PeanoNat.
Module LockLabControl.

Section Core.
Variables Node Word Aux : Type.
Variable member : Node -> Word -> Prop.
Variable well : Node -> Prop.
Variables unset spare : Node -> nat.
Variable cap : nat.

Definition Live (P : Word -> Prop) := exists w, P w.
Definition Correct (P : Word -> Prop) (r : option Word) :=
  match r with
  | Some w => P w
  | None => forall w, P w -> False
  end.

(* A single child can be justified either by exact propagation or by a
   transformation from every discarded model into the retained set. *)
Definition Retains (P Q : Word -> Prop) :=
  (forall w, Q w -> P w) /\ (forall w, P w -> exists v, Q v).

Lemma retain_by_repair (P Q A : Word -> Prop) :
  (forall w, P w <-> Q w \/ A w) ->
  (forall w, A w -> exists v, Q v) ->
  Retains P Q.
Proof.
  intros parts image. split.
  - intros w q. apply (proj2 (parts w)). left. exact q.
  - intros w p. destruct (proj1 (parts w) p) as [q|a].
    + exists w. exact q.
    + exact (image w a).
Qed.

Lemma retain_correct (P Q : Word -> Prop) (r : option Word) :
  Retains P Q -> Correct Q r -> Correct P r.
Proof.
  intros [inc cover]. destruct r as [w|]; simpl.
  - exact (inc w).
  - intros neg w p. destruct (cover w p) as [v q]. exact (neg v q).
Qed.

Definition rank (s : Node) := unset s * S cap + spare s.
Definition Descends (s t : Node) :=
  well t /\ spare t <= cap /\
  (unset t < unset s \/ (unset t = unset s /\ spare t < spare s)).

Lemma drop_rank (s t : Node) : Descends s t -> rank t < rank s.
Proof.
  intros [_ [lim [major|[eq minor]]]]. 
  - unfold rank.
    apply Nat.lt_le_trans with (m := unset t * S cap + S cap).
    + apply (proj1 (Nat.add_lt_mono_l _ _ _)).
      apply (proj2 (Nat.lt_succ_r _ _)). exact lim.
    + rewrite <- Nat.mul_succ_l.
      apply Nat.le_trans with (m := unset s * S cap).
      * apply Nat.mul_le_mono_r. exact major.
      * apply Nat.le_add_r.
  - unfold rank. rewrite eq. apply (proj1 (Nat.add_lt_mono_l _ _ _)). exact minor.
Qed.

Inductive Action : Type :=
| Found : Word -> Action
| Conflict : Action
| Restart : Node -> Action
| Branch : Node -> Node -> Action.

(* Branch arguments are already ordered by the implementation's preference. *)
Definition Valid (s : Node) (a : Action) : Prop :=
  match a with
  | Found w => member s w
  | Conflict => forall w, member s w -> False
  | Restart t => Descends s t /\ Retains (member s) (member t)
  | Branch l r => Descends s l /\ Descends s r /\
                  (forall w, member s w <-> member l w \/ member r w)
  end.

Variable next : Node -> Aux -> Action * Aux.

(* The outer None is a proof-clock exhaustion. A completed UNSAT outcome
   is Some (None, h). The two cases cannot be conflated. *)
Fixpoint eval (clock : nat) (s : Node) (h : Aux)
  : option (option Word * Aux) :=
  match clock with
  | O => None
  | S k =>
    let '(a,h1) := next s h in
    match a with
    | Found w => Some (Some w,h1)
    | Conflict => Some (None,h1)
    | Restart t => eval k t h1
    | Branch l r =>
      match eval k l h1 with
      | None => None
      | Some (Some w,h2) => Some (Some w,h2)
      | Some (None,h2) => eval k r h2
      end
    end
  end.

Theorem search_total :
  (forall s h, well s -> Valid s (fst (next s h))) ->
  forall clock s h, well s -> rank s < clock ->
    exists r h', eval clock s h = Some (r,h') /\ Correct (member s) r.
Proof.
  intros local. induction clock as [|k IH]; intros s h good enough.
  - exfalso. exact (Nat.nlt_0_r _ enough).
  - apply (proj1 (Nat.lt_succ_r _ _)) in enough.
    assert (desc : forall t, Descends s t -> rank t < k).
    { intros t D. exact (Nat.lt_le_trans _ _ _ (drop_rank s t D) enough). }
    pose proof (local s h good) as spec.
    cbn [eval]. destruct (next s h) as [a h1] eqn:E. simpl in spec.
    destruct a as [w| |t|l r]; simpl in spec.
    + exists (Some w), h1. split. reflexivity. exact spec.
    + exists None, h1. split. reflexivity. exact spec.
    + destruct spec as [D cover].
      destruct (IH t h1 (proj1 D) (desc t D)) as [ans [h2 [step cert]]].
      exists ans, h2. split. exact step. exact (retain_correct _ _ _ cover cert).
    + destruct spec as [dl [dr cover]].
      destruct (IH l h1 (proj1 dl) (desc l dl)) as [ans [h2 [step cert]]].
      rewrite step. destruct ans as [w|].
      * exists (Some w), h2. split. reflexivity.
        simpl. apply (proj2 (cover w)). left. exact cert.
      * destruct (IH r h2 (proj1 dr) (desc r dr)) as [ans2 [h3 [step2 cert2]]].
        exists ans2, h3. split. exact step2. destruct ans2 as [v|].
        -- simpl. apply (proj2 (cover v)). right. exact cert2.
        -- simpl in *. intros z mz. destruct (proj1 (cover z) mz) as [a|b].
           ++ exact (cert z a).
           ++ exact (cert2 z b).
Qed.

(* A certificate gives an answer for its binary candidate B. If it
   returns a model, coverage establishes the reverse implication. *)
Inductive Check : Type :=
| Decline : Check
| Certified : (Word -> Prop) -> option Word -> Check.

Definition Checked (F : Word -> Prop) (c : Check) :=
  match c with
  | Decline => True
  | Certified B r => (forall w, F w -> B w) /\ Correct B r /\
                     (Live B -> forall w, B w -> F w)
  end.

Definition lift (expand : Word -> Word) (r : option Word) :=
  match r with Some w => Some (expand w) | None => None end.

Definition route (c : Check) (expand : Word -> Word) (root : Node) (h : Aux)
  : option (option Word) :=
  match c with
  | Certified _ r => Some r
  | Decline =>
    match eval (S (rank root)) root h with
    | None => None
    | Some (r,_) => Some (lift expand r)
    end
  end.

(* The preprocessing obligations are demanded only on the declined path.
   expand is the identity except for Native's optional rewrite. *)
Theorem full_solve_under_contracts :
  forall (F : Word -> Prop) c expand root h,
  Checked F c ->
  (c = Decline ->
     well root /\
     (forall w, F w -> exists v, member root v) /\
     (forall v, member root v -> F (expand v)) /\
     (forall s aux, well s -> Valid s (fst (next s aux)))) ->
  exists r, route c expand root h = Some r /\ Correct F r.
Proof.
  intros F c expand root h gate rest. destruct c as [|B r].
  - destruct (rest eq_refl) as [ok [project [rebuild local]]].
    destruct (search_total local (S (rank root)) root h ok (Nat.lt_succ_diag_r _))
      as [ans [h2 [run cert]]].
    exists (lift expand ans). unfold route. rewrite run. split. reflexivity.
    destruct ans as [w|]; simpl in *.
    + exact (rebuild w cert).
    + intros w fw. destruct (project w fw) as [v p]. exact (cert v p).
  - simpl in gate. destruct gate as [forwards [cert back]].
    exists r. split. reflexivity. destruct r as [w|]; simpl in *.
    + apply back. exists w. exact cert. exact cert.
    + intros w fw. exact (cert w (forwards w fw)).
Qed.
End Core.
Print Assumptions retain_by_repair.
Print Assumptions drop_rank.
Print Assumptions search_total.
Print Assumptions full_solve_under_contracts.
End LockLabControl.

(* File search/Composition.v *)
(* A checked interface between the five developments. These relations describe
   proof obligations of the implementation. They are not extracted executions. *)
Module Joined.
Module E := ExtendProof.
Module B := GraphProof.
Module R := LockLabRepair.
Module T := LockLabControl.
Module N := NativeRewrite.
Section Composition.
Variables Node Aux Clause : Type.
Variable n bound : nat.
Variable st : Node -> E.State.
Variables free slots : Node -> nat.
Variable well : Node -> Prop.
Variable holds : Clause -> E.Word -> bool.
Variable cs : list Clause.
Definition G := R.model E.Word Clause holds cs.
Definition M (s:Node) := E.Model G (st s).
Definition down := T.Descends Node well free slots bound.
Definition action := T.Action Node E.Word.
Variable next : Node -> Aux -> action * Aux.

(* A request is tied to its restriction on total words. The propagation
   derivation must be built from E's allowed unit or XOR operations. *)
Definition stateof (t : option Node) : option E.State :=
  match t with None => None | Some r => Some (st r) end.
Definition post (t : option Node) (x:E.Word) :=
  match t with None => False | Some r => M r x end.
Definition trace (s : Node) (P:E.Word -> Prop) (t : option Node) :=
  exists req, (forall x, E.Fits req x <-> P x) /\
              E.Extends n G (st s) req (stateof t).

Lemma trace_exact : forall s P t, trace s P t ->
  forall x, post t x <-> M s x /\ P x.
Proof.
  intros s P t [req [fits ext]] x.
  pose proof (E.extension_exact n G (st s) req (stateof t) ext x) as e.
  assert (same : post t x <-> G x /\ E.Fits (st s) x /\ E.Fits req x).
  { destruct t; exact e. }
  rewrite same, fits. unfold M, E.Model. split.
  - intros [g [f p]]. split. split. exact g. exact f. exact p.
  - intros [[g f] p]. split. exact g. split. exact f. exact p.
Qed.

Definition part (s : Node) (a b : option Node) :=
  forall x, M s x <-> post a x \/ post b x.
Lemma trials_cover : forall s (t:E.Word -> bool) a b,
  trace s (fun x => t x = true) a ->
  trace s (fun x => t x = false) b -> part s a b.
Proof.
  intros s t a b left right x.
  rewrite (trace_exact _ _ _ left x), (trace_exact _ _ _ right x).
  split.
  - intro m. destruct (t x).
    + left. split. exact m. reflexivity.
    + right. split. exact m. reflexivity.
  - intros [[m _]|[m _]]; exact m.
Qed.

Definition children (a b : option Node) :=
  match a,b with
  | None,None => T.Conflict Node E.Word
  | Some l,Some r => T.Branch Node E.Word l r
  | Some t,None | None,Some t => T.Restart Node E.Word t
  end.
Definition smaller (s:Node) (a:option Node) :=
  match a with Some t => down s t | None => True end.
Definition valid := T.Valid Node E.Word M well free slots bound.

Lemma children_valid : forall s a b, smaller s a -> smaller s b ->
  part s a b -> valid s (children a b).
Proof.
  intros s [l|] [r|] dl dr parts.
  - split. exact dl. split. exact dr. exact parts.
  - split. exact dl. split.
    + intros x h. apply (proj2 (parts x)). left. exact h.
    + intros x h. destruct (proj1 (parts x) h) as [p|p].
      * exists x. exact p.
      * contradiction.
  - split. exact dr. split.
    + intros x h. apply (proj2 (parts x)). right. exact h.
    + intros x h. destruct (proj1 (parts x) h) as [p|p].
      * contradiction.
      * exists x. exact p.
  - intros x h. destruct (proj1 (parts x) h) as [p|p]; contradiction.
Qed.

(* Evidence for a main step. A failed speculative certificate is never
   evidence for Conflict. A successful one must meet R.checked. *)
Inductive Evidence (s:Node) : action -> Prop :=
| Key : forall x, M s x -> Evidence s (T.Found Node E.Word x)
| DeadEnd : E.Propagates n G (st s) None -> Evidence s (T.Conflict Node E.Word)
| Trials : forall t a b, smaller s a -> smaller s b ->
    trace s (fun x => t x = true) a -> trace s (fun x => t x = false) b ->
    Evidence s (children a b)
| Forced : forall (P:E.Word -> Prop) r, down s r ->
    (forall x, M s x -> P x) -> trace s P (Some r) ->
    Evidence s (T.Restart Node E.Word r)
| Repaired : forall u t r, down s r ->
    R.checked E.Word Clause holds cs u (E.Fits (st s)) t ->
    trace s (fun x => t x = true) (Some r) ->
    Evidence s (T.Restart Node E.Word r).

Theorem evidence_valid : forall s a, Evidence s a -> valid s a.
Proof.
  intros s a evidence.
  destruct evidence as [x mx|dead|t l r dl dr hl hr|P r dr req tr|u t r dr cert tr].
  - exact mx.
  - intros x m. exact (proj2 (E.propagation_exact n G (st s) None dead x) m).
  - exact (children_valid s l r dl dr (trials_cover s t l r hl hr)).
  - split. exact dr. split.
    + intros x h. exact (proj1 (proj1 (trace_exact _ _ _ tr x) h)).
    + intros x h. exists x. apply (proj2 (trace_exact _ _ _ tr x)).
      split. exact h. exact (req x h).
  - split. exact dr. split.
    + intros x h. exact (proj1 (proj1 (trace_exact _ _ _ tr x) h)).
    + intros x h. destruct (t x) eqn:e.
      * exists x. apply (proj2 (trace_exact _ _ _ tr x)). split. exact h. exact e.
      * assert (src : R.source E.Word Clause holds cs (E.Fits (st s)) t x).
        { split. exact (proj1 h). split. exact (proj2 h). exact e. }
        destruct (R.guarded_images _ _ _ _ _ _ _ cert x src) as [g [p val]].
        exists (R.image E.Word Clause u x). apply (proj2 (trace_exact _ _ _ tr _)).
        split. split. exact g. exact p. exact val.
Qed.

Definition Lit := B.literal nat.
Variable empty : bool.
Variable row short : Lit -> Lit -> Prop.
Variable triples : Lit -> Lit -> Lit -> Prop.
Variable order : Lit -> nat.
Definition F := B.input nat empty short triples.

(* The status here packages the original formula with the checked result.
   B.certified_sat/unsat discharge the actual binary implication obligations. *)
Inductive Gate : T.Check E.Word -> Prop :=
| Refused : Gate (T.Decline E.Word)
| Positive :
   (forall p q, B.edge nat row p q -> B.lower (order q) (order p) = false) ->
   (forall p q, short p q -> row p q) ->
   (forall p q, row p q -> short p q \/
         exists z, triples p q z /\ triples p q (B.flip nat z)) ->
   empty = false -> B.no_conflict nat order -> B.coverage nat row empty triples ->
   Gate (T.Certified E.Word F (Some (B.key nat order)))
| Negative :
   (forall p q, order p = order q -> B.path nat row p q) ->
   (forall p q, row p q -> short p q \/
         exists z, triples p q z /\ triples p q (B.flip nat z)) ->
   (empty = true \/ exists i, order (B.Pos nat i) = order (B.Neg nat i)) ->
   Gate (T.Certified E.Word F None).

Lemma gate_correct : forall c, Gate c -> T.Checked E.Word F c.
Proof.
  intros c d. destruct d as [|ord copy parents he nc cov|paths parents contra].
  - exact I.
  - split. intros x h. exact h. split.
    + exact (B.certified_sat nat row empty order ord short triples copy parents he nc cov).
    + intros _ x h. exact h.
  - split. intros x h. exact h. split.
    + intros x f. apply (B.certified_unsat nat row empty order paths short triples parents contra).
      exists x. exact f.
    + intros _ x h. exact h.
Qed.

(* Agreement of the two encodings is an explicit bridge premise. *)
Inductive Prepared : (E.Word -> E.Word) -> Prop :=
| Original : (forall x, F x <-> G x) -> Prepared (fun x => x)
| Rewritten : forall f r, N.justified f r ->
    (forall x, F x <-> N.models x f) ->
    (forall x, G x <-> N.models x (N.rewrite r f)) ->
    Prepared (N.expand r).

Lemma prepared_correct : forall expand, Prepared expand ->
  (forall x, F x -> G x) /\ (forall x, G x -> F (expand x)).
Proof.
  intros expand p. destruct p as [equiv|f r just raw edited].
  - split. intros x. exact (proj1 (equiv x)). intros x. exact (proj2 (equiv x)).
  - split.
    + intros x h. apply (proj2 (edited x)).
      exact (N.original_projects f r just x (proj1 (raw x) h)).
    + intros x h. apply (proj2 (raw _)).
      exact (proj1 (N.expansion_identity r f x) (proj1 (edited x) h)).
Qed.

Theorem composition :
  forall c expand root aux, Gate c ->
  (c = T.Decline E.Word ->
     Prepared expand /\ well root /\
     (forall x, G x -> E.Fits (st root) x) /\
     (forall s h, well s -> Evidence s (fst (next s h)))) ->
  exists answer,
    T.route Node E.Word Aux free slots bound next c expand root aux = Some answer /\
    T.Correct E.Word F answer.
Proof.
  intros c expand root aux check fall.
  apply (T.full_solve_under_contracts Node E.Word Aux M well free slots bound
           next F c expand root aux (gate_correct c check)).
  intro declined. destruct (fall declined) as [prep [ok [units local]]].
  destruct (prepared_correct _ prep) as [proj rebuild].
  split. exact ok. split.
  - intros x h. exists x. split. exact (proj x h). exact (units x (proj x h)).
  - split.
    + intros x p. exact (rebuild x (proj1 p)).
    + intros s h g. exact (evidence_valid _ _ (local s h g)).
Qed.
End Composition.
Print Assumptions trace_exact.
Print Assumptions trials_cover.
Print Assumptions evidence_valid.
Print Assumptions gate_correct.
Print Assumptions prepared_correct.
Print Assumptions composition.
End Joined.
(* Functional projection of the four source methods. Expression and command
   terms below are generated from Python ASTs. The decoder is trusted.
   Payload represents the returned (status,key) pair. Events are newest first. *)
Require Import Coq.Arith.PeanoNat Coq.Lists.List.
Module SourceDispatch.
Inductive policy := Unified | Native.
Inductive guard :=
  | Enabled | Supported | Declined | Cold | InvalidBounds.
Inductive command :=
  | Metadata
  | Then (a b:command)
  | IfThen (g:guard) (yes no:command)
  | InvokeCpp | ReturnPython | ReturnCurrent
  | CheckerCall (body:command)
  | CheckLimit (cap:nat) (body:command)
  | Load (which:policy) | ReturnEngine (which:policy)
  | RaiseLimit.

Definition ucap : nat := 8 * 16.
Definition ncap : nat := 16 * 16.
Local Opaque ucap ncap.
(* AUTOGENERATED *)
Definition invalid (n m limit rowcap:nat) := (orb (negb (andb (Nat.leb 1 n) (Nat.leb n limit))) (negb (Nat.leb m rowcap))).
Definition checker := (Then (IfThen Enabled (Then InvokeCpp (IfThen Supported ReturnCurrent Metadata)) Metadata) ReturnPython).
Definition validate := (Then Metadata (IfThen InvalidBounds RaiseLimit Metadata)).
Definition unified := (Then (CheckerCall checker) (Then (IfThen Declined (Then (CheckLimit ucap validate) (Then (IfThen Cold (Load Unified) Metadata) (ReturnEngine Unified))) Metadata) (Then Metadata (Then Metadata ReturnCurrent)))).
Definition native := (Then Metadata (Then (CheckerCall checker) (Then (IfThen Declined (Then (CheckLimit ncap validate) (Then (IfThen Cold (Load Native) Metadata) (ReturnEngine Native))) Metadata) (Then Metadata (Then Metadata (Then Metadata (Then Metadata ReturnCurrent))))))).
(* END AUTOGENERATED *)

Section Method.
Variables Rows Payload : Type.
Variable original : Rows.
Variables n m rowcap : nat.
(* m is the length of original; rowcap specializes to 100000 in the source. *)
Variables enabled warm flag : bool.
(* cpp=None means NotImplemented. cpp=Some None is a decline. The
   reference checker uses None for a decline. No decision is inferred here. *)
Variable cpp : option (option Payload).
Variable py : option Payload.
Variable engine : Payload.

Inductive event :=
  | ViaCpp (vars:nat) (rows:Rows) (decision_only:bool)
  | ViaPython (vars:nat) (rows:Rows) (decision_only:bool)
  | Validate (vars:nat) (rows:Rows) (lim:nat)
  | Construct (which:policy) (rewrite:bool)
  | Fallback (which:policy) (vars:nat) (rows:Rows) (trace:bool).
Definition log := list event.
Definition cell := option (option Payload).
Inductive result :=
  | Continue (r:cell) (events:log)
  | Returned (r:cell) (events:log)
  | Raised (events:log).

Definition guard_value (g:guard) (limit:nat) (r:cell) : bool :=
  match g with
  | Enabled => enabled
  | Supported => match r with None => false | Some _ => true end
  | Declined => match r with Some None => true | _ => false end
  | Cold => negb warm
  | InvalidBounds => invalid n m limit rowcap
  end.

Fixpoint run (op:command) (limit:nat) (r:cell) (e:log) : result :=
  match op with
  | Metadata => Continue r e
  | Then a b =>
    match run a limit r e with
    | Continue v h => run b limit v h
    | out => out
    end
  | IfThen g a b =>
    if guard_value g limit r then run a limit r e else run b limit r e
  | InvokeCpp => Continue cpp (ViaCpp n original false :: e)
  | ReturnPython => Returned (Some py) (ViaPython n original false :: e)
  | ReturnCurrent => Returned r e
  | CheckerCall body =>
    match run body limit None e with
    | Returned v h => Continue v h
    | other => other
    end
  | CheckLimit cap body => run body cap r (Validate n original cap :: e)
  | Load w => Continue r
       (Construct w (match w with Unified => false | Native => flag end) :: e)
  | ReturnEngine w => Returned (Some (Some engine))
       (Fallback w n original (match w with Unified => flag | Native => false end) :: e)
  | RaiseLimit => Raised e
  end.

Definition choose (e:log) : option Payload * log :=
  if enabled then
    match cpp with
    | Some v => (v, ViaCpp n original false :: e)
    | None => (py, ViaPython n original false :: ViaCpp n original false :: e)
    end
  else (py, ViaPython n original false :: e).

Theorem checker_exact : forall e,
   run checker 0 None e =
   Returned (Some (fst (choose e))) (snd (choose e)).
Proof.
  intro e. unfold choose. cbn [run checker guard_value]. destruct enabled, cpp; reflexivity.
Qed.

Definition inside (limit:nat) :=
  andb (Nat.leb 1 n) (andb (Nat.leb n limit) (Nat.leb m rowcap)).
Theorem validation_exact : forall limit r e,
  run validate limit r e = if inside limit then Continue r e else Raised e.
Proof.
  intros limit r e. cbn [run validate guard_value]. unfold invalid, inside.
  destruct (Nat.leb 1 n), (Nat.leb n limit), (Nat.leb m rowcap); reflexivity.
Qed.

Definition limit_for (w:policy) := match w with Unified => ucap | Native => ncap end.
Definition expected (w:policy) (selection : option Payload * log) : result :=
  let '(a,e) := selection in
  match a with
  | Some v => Returned (Some (Some v)) e
  | None =>
    let h := Validate n original (limit_for w) :: e in
    if inside (limit_for w) then
      let tail := if warm then h else
        Construct w (match w with Native => flag | Unified => false end) :: h in
      Returned (Some (Some engine))
        (Fallback w n original (match w with Native => false | Unified => flag end) :: tail)
    else Raised h
  end.

Definition source (w:policy) := match w with Unified => unified | Native => native end.

Local Opaque checker validate.
Theorem wrapper_exact : forall w e,
  run (source w) 0 None e = expected w (choose e).
Proof.
  intros w e. destruct w;
    cbn [source unified native run];
    rewrite checker_exact;
    destruct (choose e) as [[p|] h]; cbn [run fst snd guard_value expected limit_for];
    try reflexivity;
    rewrite validation_exact;
    match goal with
    | |- context [inside ?limit] => destruct (inside limit)
    end; destruct warm; reflexivity.
Qed.

Theorem within_limits : forall w, 1 <= n -> n <= limit_for w -> m <= rowcap ->
   inside (limit_for w) = true.
Proof.
  intros w lo hi count. unfold inside.
  rewrite (proj2 (Nat.leb_le _ _) lo), (proj2 (Nat.leb_le _ _) hi),
          (proj2 (Nat.leb_le _ _) count). reflexivity.
Qed.

(* This is the property consumed at the external boundary. Successful
   certification gives its own payload. Under a decline the original
   engine supplies the answer. A numeric exception is unreachable. *)
Theorem answer_origin : forall w e,
   (fst (choose e) = None -> 1 <= n /\ n <= limit_for w /\ m <= rowcap) ->
   exists events, run (source w) 0 None e =
       Returned (Some (Some (match fst (choose e) with
                            | Some v => v | None => engine end))) events.
Proof.
  intros w e good. rewrite wrapper_exact. destruct (choose e) as [[v|] h].
  - exists h. reflexivity.
  - destruct (good eq_refl) as [lo [hi count]].
    unfold expected. rewrite (within_limits w lo hi count). eexists. reflexivity.
Qed.

Theorem decision_transfer : forall (valid:Payload -> Prop) w e,
  (forall v, fst (choose e) = Some v -> valid v) ->
  (fst (choose e) = None -> 1 <= n /\ n <= limit_for w /\ m <= rowcap /\ valid engine) ->
  exists payload events, valid payload /\
    run (source w) 0 None e = Returned (Some (Some payload)) events.
Proof.
  intros valid w e cert fall.
  assert (admissible : fst (choose e) = None ->
      1 <= n /\ n <= limit_for w /\ m <= rowcap).
  { intro declined. destruct (fall declined) as [lo [hi [count ok]]].
    split. exact lo. split. exact hi. exact count. }
  destruct (answer_origin w e admissible) as [events H].
  destruct (fst (choose e)) as [v|].
  - exists v, events. split. exact (cert v eq_refl). exact H.
  - exists engine, events. split. exact (proj2 (proj2 (proj2 (fall eq_refl)))). exact H.
Qed.
End Method.
Print Assumptions checker_exact.
Print Assumptions validation_exact.
Print Assumptions wrapper_exact.
Print Assumptions within_limits.
Print Assumptions answer_origin.
Print Assumptions decision_transfer.
End SourceDispatch.
(* Append to LockLab07.v. First-pass push and pop events and second-pass
   discovery blocks, abstracting away slots, addresses and stuttering scans. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat.
Module TraversalRefinement.
Module B := GraphProof.
Import ListNotations.

Section OnGraph.
Variable A : Type.
Notation V := (B.literal A).
Variable row : V -> V -> Prop.
Notation E := (B.edge A row).
Notation P := (B.path A row).
Variable rank : V -> nat.

Lemma chain : forall x y z, P x y -> P y z -> P x z.
Proof.
  intros x y z h t. induction t as [u|u v w _ ih e].
  - exact h.
  - exact (B.step A row x v w (ih h) e).
Qed.

(* s has stack top first. d has the most recently popped vertex first.
   A close is legal only if every outgoing destination was discovered. *)
Inductive First : list V -> list V -> Prop :=
| Start : First [] []
| Push : forall s d x, First s d -> ~ In x (s++d) ->
    (s=[] \/ exists p rest, s=p::rest /\ E p x) -> First (x::s) d
| Pop : forall x s d, First (x::s) d ->
    (forall v, E x v -> In v ((x::s)++d)) -> First s (x::d).

Definition Frame (r:V) (above d:list V) :=
  exists Z:V->Prop, Z r /\ (forall v, In v above -> Z v) /\
    (forall v, Z v -> P r v) /\
    (forall u v, In u d -> E u v -> Z v -> Z u).
Fixpoint Stack (s a d:list V) : Prop :=
  match s with
  | [] => True
  | r::tl => Frame r a d /\ Stack tl (r::a) d
  end.
Fixpoint Ordered (d:list V) : Prop :=
  match d with [] => True | r::tl => Frame r [] tl /\ Ordered tl end.
Definition Sealed (s d:list V) :=
  forall u v, In u d -> E u v -> In v (s++d).

Lemma enter : forall s a d p x, Stack s a d ->
  (In p a \/ exists tl, s=p::tl) -> E p x ->
  (forall u, In u d -> E u x -> False) ->
  Stack s (a++[x]) d.
Proof.
  induction s as [|r tl ih]; intros a d p x stk pos arc fresh.
  - exact I.
  - destruct stk as [[Z [rz [az [path cl]]]] tail].
    assert (here: Z p).
    { destruct pos as [pa|[t eq]]. exact (az p pa).
      injection eq. intros. subst. exact rz. }
    split.
    + exists (fun v => Z v \/ x=v). split. left. exact rz. split.
      * intros v h. destruct (in_app_or _ _ _ h) as [h1|[e|c]].
        -- left. exact (az v h1).
        -- right. exact e.
        -- contradiction.
      * split.
        -- intros v [ok|eq]. exact (path v ok). subst v.
           exact (B.step A row r p x (path p here) arc).
        -- intros u v hu e [ok|eq]. left. exact (cl u v hu e ok).
           subst v. contradiction (fresh u hu e).
    + apply (ih (r::a) d p x tail).
      * left. destruct pos as [pa|[t eq]]. right. exact pa.
        left. injection eq. intros. subst. reflexivity.
      * exact arc.
      * exact fresh.
Qed.

Lemma retire : forall s a d x, Stack s (a++[x]) d -> Stack s a (x::d).
Proof.
  induction s as [|r tl ih]; intros a d x h. exact I.
  destruct h as [[Z [rz [az [path cl]]]] tail]. split.
  - exists Z. split. exact rz. split.
    + intros v hv. apply az. apply in_or_app. left. exact hv.
    + split. exact path. intros u v [eq|hu] e zv.
      * subst u. apply az. apply in_or_app. right. left. reflexivity.
      * exact (cl u v hu e zv).
  - exact (ih (r::a) d x tail).
Qed.

Theorem first_sound : forall s d, First s d -> Sealed s d /\ Stack s [] d /\ Ordered d.
Proof.
  intros s d log. induction log as [|s d x _ [seal [stk ord]] fresh pred
                                  |x s d _ [seal [[frm rest] ord]] scanned].
  - split. intros u v h. contradiction. split; exact I.
  - assert (no:forall u, In u d -> E u x -> False).
    { intros u h e. exact (fresh (seal u x h e)). }
    split.
    + intros u v h e. right. exact (seal u v h e).
    + split.
      * split.
        -- exists (fun v => x=v). split. reflexivity. split.
           ++ intros v h. contradiction.
           ++ split. intros v eq. subst v. apply B.here.
              intros u v h e eq. subst v. contradiction (no u h e).
        -- destruct pred as [eq|[p [t [eq e]]]].
           ++ subst. exact I.
           ++ apply (enter s [] d p x stk). right. exists t. exact eq.
              exact e. exact no.
      * exact ord.
  - split.
    + intros u v hu e.
      assert (hit: In v ((x::s)++d)).
      { destruct hu as [eq|h]. subst u. exact (scanned v e). exact (seal u v h e). }
      apply in_or_app. destruct hit as [eq|tail].
      * right. left. exact eq.
      * destruct (in_app_or _ _ _ tail) as [a|b].
        left. exact a. right. right. exact b.
    + split. exact (retire s [] d x rest). split. exact frm. exact ord.
Qed.

(* The second pass starts a fresh seed r. Each subsequent push follows
   an original edge in reverse and marks an unassigned predecessor. *)
Inductive Flood (r:V) (old:list V) : list V -> Prop :=
| Seed : ~ In r old -> Flood r old [r]
| Visit : forall u v acc, Flood r old acc -> In v acc -> E u v ->
    ~ In u (acc++old) -> Flood r old (u::acc).

Lemma flood_sound : forall r old tail block,
  Frame r [] tail ->
  (forall u v, E u v -> In u ((r::tail)++old)) ->
  Flood r old block ->
  forall u, In u block -> P u r /\ P r u.
Proof.
  intros r old tail block [Z [rz [_ [path cl]]]] dom log.
  assert (inv: forall u, In u block -> P u r /\ Z u).
  { induction log as [notold|u v acc _ ih hv edge fresh].
    - intros w [eq|h]. subst w. split. apply B.here. exact rz. contradiction.
    - intros w [eq|h].
      + subst w. destruct (ih v hv) as [vr zv]. split.
        * apply (chain u v r). exact (B.step A row u u v (B.here A row u) edge).
          exact vr.
        * destruct (dom u v edge) as [same|seen]. subst u. exact rz.
          destruct (in_app_or _ _ _ seen) as [earlier|past].
          -- exact (cl u v earlier edge zv).
          -- exfalso. apply fresh. apply in_or_app. right. exact past.
      + exact (ih w h). }
  intros u h. destruct (inv u h) as [a b]. split. exact a. exact (path u b).
Qed.

Inductive Reverse : list V -> list V -> nat -> list V -> nat -> Prop :=
| Stop : forall old k, Reverse [] old k old k
| Skip : forall r tail old k done m, In r old ->
    Reverse tail old k done m -> Reverse (r::tail) old k done m
| Assign : forall r tail old k block done m, Flood r old block ->
    (forall v, In v block -> rank v=k) ->
    (forall u v, In v block -> E u v -> In u (block++old)) ->
    Reverse tail (block++old) (S k) done m -> Reverse (r::tail) old k done m.

Definition Valid (old:list V) (k:nat) :=
  (forall v, In v old -> rank v < k) /\
  (forall u v, In v old -> E u v -> In u old /\ rank u <= rank v) /\
  (forall u v, In u old -> In v old -> rank u=rank v -> P u v).


Lemma extend_valid : forall old block k r, Valid old k ->
  (forall x, In x block -> P x r /\ P r x) ->
  (forall x, In x block -> rank x=k) ->
  (forall u v, In v block -> E u v -> In u (block++old)) ->
  Valid (block++old) (S k).
Proof.
  intros old block k r [lim [ord same]] both num scan. split.
  - intros v h. destruct (in_app_or _ _ _ h) as [b|o].
    + rewrite (num v b). apply Nat.lt_succ_diag_r.
    + exact (Nat.lt_trans _ _ _ (lim v o) (Nat.lt_succ_diag_r k)).
  - split.
    + intros u v h e. destruct (in_app_or _ _ _ h) as [b|o].
      * pose proof (scan u v b e) as hit. split. exact hit.
        rewrite (num v b). destruct (in_app_or _ _ _ hit) as [a|prior].
        -- rewrite (num u a). apply Nat.le_refl.
        -- apply Nat.lt_le_incl. exact (lim u prior).
      * destruct (ord u v o e) as [a rankOK]. split.
        -- apply in_or_app. right. exact a.
        -- exact rankOK.
    + intros u v hu hv eq.
      destruct (in_app_or _ _ _ hu) as [a|a]; destruct (in_app_or _ _ _ hv) as [b|b].
      * exact (chain u r v (proj1 (both u a)) (proj2 (both v b))).
      * rewrite (num u a) in eq. exfalso. exact (Nat.lt_neq _ _ (lim v b) (eq_sym eq)).
      * rewrite (num v b) in eq. exfalso. exact (Nat.lt_neq _ _ (lim u a) eq).
      * exact (same u v a b eq).
Qed.

Lemma seed_in : forall r old block, Flood r old block -> In r block.
Proof.
  intros r old block log. induction log. left. reflexivity. right. exact IHlog.
Qed.

Theorem reverse_sound : forall todo old k done m,
  Reverse todo old k done m -> Ordered todo -> Valid old k ->
  (forall u v, E u v -> In u (todo++old)) ->
  Valid done m /\ incl (todo++old) done.
Proof.
  intros todo old k done m log.
  induction log as [old k|r tail old k done m was _ ih
                       |r tail old k block done m flood num scan _ ih];
    intros ordered prior dom.
  - split. exact prior. intros v h. exact h.
  - assert (incl1:incl ((r::tail)++old) (tail++old)).
    { intros v [eq|rest]. subst v. apply in_or_app. right. exact was. exact rest. }
    destruct (ih (proj2 ordered) prior (fun u v e => incl1 u (dom u v e))) as [ok inc].
    split. exact ok. intros v h. exact (inc v (incl1 v h)).
  - assert (incl1:incl ((r::tail)++old) (tail++(block++old))).
    { intros v [eq|rest].
      - subst v. apply in_or_app. right. apply in_or_app. left. exact (seed_in _ _ _ flood).
      - apply in_or_app. destruct (in_app_or _ _ _ rest) as [a|b].
        + left. exact a.
        + right. apply in_or_app. right. exact b. }
    pose proof (flood_sound r old tail block (proj1 ordered) dom flood) as both.
    pose proof (extend_valid old block k r prior both num scan) as after.
    destruct (ih (proj2 ordered) after (fun u v e => incl1 u (dom u v e))) as [ok inc].
    split. exact ok. intros v h. exact (inc v (incl1 v h)).
Qed.

Lemma lower_le : forall n m, n <= m -> B.lower m n = false.
Proof.
  induction n as [|n ih]; intros [|m] h; simpl; try reflexivity.
  - exfalso. exact (Nat.nle_succ_0 n h).
  - apply ih. apply (proj2 (Nat.succ_le_mono _ _)). exact h.
Qed.

(* A compact traversal may omit isolated variables. The last premise
   gives omitted literals their own unused, pairwise-distinct numbers. *)
Definition Trace :=
  exists finish done m, First [] finish /\ Reverse finish [] 0 done m /\
    (forall u v, E u v -> In u finish /\ In v finish) /\
    (forall u v, rank u = rank v -> u=v \/ (In u finish /\ In v finish)).

Theorem ranks_from_events : Trace ->
  (forall u v, E u v -> B.lower (rank v) (rank u) = false) /\
  (forall u v, rank u=rank v -> P u v).
Proof.
  intros [finish [done [m [first [rev [ends outside]]]]]].
  assert (empty:Valid [] 0).
  { split. intros u h. contradiction. split; intros u v h; contradiction. }
  assert (dom:forall u v, E u v -> In u (finish++[])).
  { intros u v e. apply in_or_app. left. exact (proj1 (ends u v e)). }
  destruct (reverse_sound _ _ _ _ _ rev (proj2 (proj2 (first_sound _ _ first))) empty dom)
    as [[_ [ord same]] inc].
  rewrite app_nil_r in inc. split.
  - intros u v e. apply lower_le. exact (proj2 (ord u v (inc v (proj2 (ends u v e))) e)).
  - intros u v eq. destruct (outside u v eq) as [id|[a b]].
    + subst v. apply B.here.
    + exact (same u v (inc u a) (inc v b) eq).
Qed.

Theorem traversal_binary : Trace -> forall empty,
  (exists x, B.base A row empty x) <-> (empty=false /\ B.no_conflict A rank).
Proof.
  intros t empty. destruct (ranks_from_events t) as [a b].
  exact (B.base_equivalence A row empty rank a b).
Qed.


End OnGraph.

Section Gate.
Variable empty : bool.
Variables row short : B.literal nat -> B.literal nat -> Prop.
Variable triples : B.literal nat -> B.literal nat -> B.literal nat -> Prop.
Variable order : B.literal nat -> nat.
Hypothesis traversal : Trace nat row order.
Hypothesis parents : forall p q, row p q -> short p q \/
         exists z, triples p q z /\ triples p q (B.flip nat z).

Theorem gate_sat :
  (forall p q, short p q -> row p q) ->
  empty = false -> B.no_conflict nat order -> B.coverage nat row empty triples ->
  Joined.Gate empty row short triples order
    (LockLabControl.Certified ExtendProof.Word (B.input nat empty short triples)
      (Some (B.key nat order))).
Proof.
  intros copy he nc coverage. apply Joined.Positive.
  - exact (proj1 (ranks_from_events nat row order traversal)).
  - exact copy.
  - exact parents.
  - exact he.
  - exact nc.
  - exact coverage.
Qed.

Theorem gate_unsat :
  (empty = true \/ exists i, order (B.Pos nat i) = order (B.Neg nat i)) ->
  Joined.Gate empty row short triples order
    (LockLabControl.Certified ExtendProof.Word (B.input nat empty short triples) None).
Proof.
  intro reason. apply Joined.Negative.
  - exact (proj2 (ranks_from_events nat row order traversal)).
  - exact parents.
  - exact reason.
Qed.
End Gate.

Print Assumptions first_sound.
Print Assumptions flood_sound.
Print Assumptions reverse_sound.
Print Assumptions ranks_from_events.
Print Assumptions traversal_binary.
Print Assumptions gate_sat.
Print Assumptions gate_unsat.
End TraversalRefinement.
(* Flatten the optional Native representative traversal into writes and
   inspections. Stack scheduling is abstracted. At a new root, all outgoing
   arcs of previously assigned vertices must have been inspected. *)
Module RewriteRef.
Module N := NativeRewrite.
Section FromRows.
Variable f : N.Formula.

(* A row viewed as a set of signed literals in arbitrary order. *)
Definition parent (allowed : N.Lit -> Prop) :=
  exists c, In c f /\ forall a, In a c -> allowed a.
Inductive made (a b : N.Lit) : Prop :=
| from_two : parent (fun l => l=a \/ l=b) -> made a b
| from_three : forall z,
    parent (fun l => l=a \/ l=b \/ l=z) ->
    parent (fun l => l=a \/ l=b \/ l=N.opp z) -> made a b.

Lemma parent_true A k : parent A -> N.models k f ->
  exists x, A x /\ N.value k x = true.
Proof.
  intros [c [occ incl]] ok. destruct (ok c occ) as [x [inc val]].
  exists x. split. exact (incl x inc). exact val.
Qed.

Lemma made_sound a b : made a b -> N.binary f a b.
Proof.
  intros recipe k model. destruct recipe as [p|z p q].
  - destruct (parent_true _ _ p model) as [x [[ -> | ->] val]]; auto.
  - destruct (parent_true _ _ p model) as [x [[ -> |[ -> | ->]] val]]; auto.
    destruct (parent_true _ _ q model) as [x [[ -> |[ -> | ->]] other]]; auto.
    rewrite N.opp_value, val in other. discriminate.
Qed.

(* Both append directions are represented. The arc predicate describes
   the adjacency entries actually produced, never all implied equations. *)
Definition Link := nat -> nat -> bool -> Prop.
Variable put : Link.
Hypothesis origin : forall i j d, put i j d ->
  exists a b, made (i,a) (j,b) /\ made (i, negb a) (j, negb b)
    /\ d = negb (xorb a b).
Definition adj (i j:nat) (d:bool) := put i j d \/ put j i d.
Lemma mirror i j d : adj i j d -> adj j i d.
Proof. intros [p|p]; [right|left]; exact p. Qed.
Lemma reverse a b : N.binary f a b -> N.binary f b a.
Proof. intros h k m. destruct (h k m); auto. Qed.
Lemma graph_edge i j d : adj i j d -> N.edge f i j d.
Proof.
  intros [p|p].
  - destruct (origin _ _ _ p) as [a [b [x [y e]]]].
    exists a,b. split. exact (made_sound _ _ x). split. exact (made_sound _ _ y). exact e.
  - destruct (origin _ _ _ p) as [b [a [x [y e]]]].
    exists a,b. split. apply reverse. exact (made_sound _ _ x).
    split. apply reverse. exact (made_sound _ _ y).
    rewrite e. destruct a,b; reflexivity.
Qed.

Definition Table := nat -> option N.Lit.
Definition record (r:Table) (i:nat) (v:N.Lit) : Table :=
  fun j => if Nat.eq_dec j i then Some v else r j.
Definition extended (r s:Table) := forall i v, r i = Some v -> s i = Some v.
Lemma keeps r i v : r i = None -> extended r (record r i v).
Proof.
  intros free j w old. unfold record. destruct (Nat.eq_dec j i) as [ -> |neq].
  - rewrite free in old. discriminate.
  - exact old.
Qed.

(* seen u v records a successful inspection of u -> v. The root can change
   only once the previous stack has been drained and every arc was scanned.
   The abstract schedule permits a broader class than strict LIFO. *)
Definition Marks := nat -> nat -> Prop.
Definition add (seen:Marks) (i j:nat) : Marks :=
  fun a b => seen a b \/ (a=i /\ b=j).
Inductive trace : nat -> Table -> Marks -> Prop :=
| init : trace 0 (fun _ => None) (fun _ _ => False)
| seed : forall active r seen x,
    trace active r seen -> r x = None ->
    (forall i v j d, r i = Some v -> adj i j d -> seen i j) ->
    trace x (record r x (x,false)) seen
| discover : forall active r seen i j d s,
    trace active r seen -> r i = Some (active,s) -> adj i j d -> r j = None ->
    trace active (record r j (active, xorb s d)) (add seen i j)
| agree : forall active r seen i j d s,
    trace active r seen -> r i = Some (active,s) -> adj i j d ->
    r j = Some (active, xorb s d) -> trace active r (add seen i j).

Definition paths (r:Table) := forall i a s, r i = Some (a,s) -> N.path f a i s.
Definition inspected (r:Table) (seen:Marks) :=
  forall i j, seen i j -> exists a s t, r i = Some (a,s) /\ r j = Some (a,t).
Definition completed active (r:Table) (seen:Marks) :=
  forall i a s j d, r i = Some (a,s) -> a <> active -> adj i j d -> seen i j.

Lemma grow_paths r i a s : paths r -> N.path f a i s -> paths (record r i (a,s)).
Proof.
  intros old new j b t eq. unfold record in eq.
  destruct (Nat.eq_dec j i) as [ -> |neq].
  - inversion eq. subst. exact new.
  - exact (old _ _ _ eq).
Qed.
Lemma keep_seen r r' seen : extended r r' -> inspected r seen -> inspected r' seen.
Proof.
  intros ext old i j h. destruct (old _ _ h) as [a [s [t [p q]]]].
  exists a,s,t. split; apply ext; assumption.
Qed.
Lemma mark r seen i j a s t : inspected r seen ->
  r i = Some (a,s) -> r j = Some (a,t) -> inspected r (add seen i j).
Proof.
  intros old hi hj u v [prior |[ -> ->]].
  - exact (old u v prior).
  - exists a,s,t. auto.
Qed.

Theorem invariant active r seen : trace active r seen ->
  paths r /\ inspected r seen /\ completed active r seen.
Proof.
  intro H. induction H as [|a r seen x tr [p [q c]] free drained|
    a r seen i j d s tr [p [q c]] hi link free|
    a r seen i j d s tr [p [q c]] hi link hj].
  - unfold paths,inspected,completed. simpl. split.
    + intros i a s no. discriminate.
    + split. intros i j no. contradiction. intros i a s j d no. discriminate.
  - split.
    + apply grow_paths. exact p. constructor.
    + split.
      * eapply keep_seen. apply keeps. exact free. exact q.
      * intros i b t j d h diff link. unfold record in h.
        destruct (Nat.eq_dec i x).
        -- inversion h. subst. contradiction.
        -- exact (drained i _ j d h link).
  - split.
    + apply grow_paths. exact p. eapply N.step. exact (p _ _ _ hi).
      apply graph_edge. exact link.
    + split.
      * eapply mark with (a:=a) (s:=s) (t:=xorb s d).
        -- eapply keep_seen. apply keeps. exact free. exact q.
        -- apply (keeps _ _ _ free). exact hi.
        -- unfold record. destruct (Nat.eq_dec j j); [reflexivity|contradiction].
      * intros k b t l e h diff arc. left. unfold record in h.
        destruct (Nat.eq_dec k j).
        -- inversion h. subst. contradiction.
        -- exact (c k b t l e h diff arc).
  - split. exact p. split.
    + eapply mark. exact q. exact hi. exact hj.
    + intros k b t l e h diff arc. left. exact (c k b t l e h diff arc).
Qed.

(* A contradiction compares signed representatives. If the neighbor had
   another root, it was processed earlier and the reverse arc forces
   the two vertices to have the same root. *)
Theorem mismatch_unsat active r seen i j d s b t :
  trace active r seen -> r i = Some (active,s) -> adj i j d ->
  r j = Some (b,t) -> (b,t) <> (active,xorb s d) -> ~ N.sat f.
Proof.
  intros tr hi link hj diff. destruct (invariant _ _ _ tr) as [p [q c]].
  destruct (Nat.eq_dec b active) as [eq |neq].
  - subst b. eapply N.conflicting_paths.
    + exact (p _ _ _ hj).
    + eapply N.step. exact (p _ _ _ hi). exact (graph_edge _ _ _ link).
    + intro e. apply diff. rewrite e. reflexivity.
  - destruct (q _ _ (c j b t i d hj neq (mirror _ _ _ link))) as [z [u [v [x y]]]].
    rewrite hi in y. rewrite hj in x. inversion x. inversion y. subst. contradiction.
Qed.

(* A totalized partial table is also useful at intermediate trace points.
   The concrete rewrite indexes only variables covered by its outer loop. *)
Definition total (r:Table) : N.Rep :=
  fun i => match r i with Some v => v | None => (i,false) end.
Theorem traced_paths active r seen : trace active r seen -> N.justified f (total r).
Proof.
  intros h row x _ _. destruct (invariant _ _ _ h) as [p _].
  unfold total. destruct (r (fst x)) as [[b t]|] eqn:e.
  - exact (p _ _ _ e).
  - constructor.
Qed.

Theorem traced_rewrite active r seen : trace active r seen ->
  (N.sat (N.rewrite (total r) f) <-> N.sat f).
Proof. intro h. apply N.rewrite_correct. exact (traced_paths _ _ _ h). Qed.
End FromRows.
Print Assumptions made_sound.
Print Assumptions graph_edge.
Print Assumptions invariant.
Print Assumptions mismatch_unsat.
Print Assumptions traced_paths.
Print Assumptions traced_rewrite.
End RewriteRef.
(* Mechanized representation bridge for the statement Joined.Prepared.
   Logical variable indexes are zero-based. The sign bit means negative. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module WitnessRef.
Module B := GraphProof.
Module N := NativeRewrite.
Module R := LockLabRepair.
Definition L := B.literal nat.
Definition lit (x:N.Lit) : L := if snd x then B.Neg nat (fst x) else B.Pos nat (fst x).
Lemma sign_agrees : forall w x, B.bit nat w (lit x) = N.value w x.
Proof.
  intros w [i s]. unfold N.value, lit. destruct s; simpl; destruct (w i); reflexivity.
Qed.
Definition empty (f:N.Formula) :=
  existsb (fun c => match c with [] => true | _ => false end) f.
Lemma empty_spec : forall f, empty f = true <-> In [] f.
Proof.
  intros f. unfold empty. rewrite existsb_exists. split.
  - intros [[|x xs] [mem T]]. exact mem. discriminate.
  - intro m. exists []. split. exact m. reflexivity.
Qed.
(* A singleton is presented to the implication graph as a repeated pair.
   Relation membership permits either order of a pair and all six triple orders. *)
Definition pairs (f:N.Formula) (p q:L) :=
  exists c, In c f /\ length c <= 2 /\
    forall z, In z (map lit c) <-> z=p \/ z=q.
Definition triples (f:N.Formula) (p q r:L) :=
  exists c, In c f /\ length c = 3 /\
    forall z, In z (map lit c) <-> z=p \/ z=q \/ z=r.
Definition rows (f:N.Formula) := forall c, In c f -> length c <= 3.
Definition inGraph (f:N.Formula) :=
  B.input nat (empty f) (pairs f) (triples f).
Lemma at_lit : forall w c z, In z (map lit c) -> B.bit nat w z = true -> N.holds w c.
Proof.
  intros w c z contained positive. apply in_map_iff in contained.
  destruct contained as [x [e m]]. subst z. exists x. split. exact m.
  rewrite sign_agrees in positive. exact positive.
Qed.
Lemma to_graph : forall f w, N.models w f -> inGraph f w.
Proof.
  intros f w sat. split.
  - destruct (empty f) eqn:eq. 
    + apply empty_spec in eq. destruct (sat [] eq) as [x [h _]]. contradiction.
    + reflexivity.
  - split.
    + intros p q [c [m [_ rule]]]. destruct (sat c m) as [x [h v]].
      rewrite <- sign_agrees in v. destruct (proj1 (rule _) (in_map lit c x h)) as [a|b].
      * rewrite a in v. left. exact v.
      * rewrite b in v. right. exact v.
    + intros p q r [c [m [_ rule]]]. destruct (sat c m) as [x [h v]].
      rewrite <- sign_agrees in v. destruct (proj1 (rule _) (in_map lit c x h)) as [a|[b|d]].
      * rewrite a in v. left. left. exact v.
      * rewrite b in v. left. right. exact v.
      * rewrite d in v. right. exact v.
Qed.

Lemma from_graph : forall f w, rows f -> inGraph f w -> N.models w f.
Proof.
  intros f w small [he [p t]] c m. specialize (small c m).
  destruct c as [|a [|b [|d [|e rest]]]].
  - apply (proj2 (empty_spec f)) in m. rewrite he in m. discriminate.
  - assert (q:pairs f (lit a) (lit a)).
    { exists [a]. split. exact m. split. repeat constructor.
      intro z. simpl. intuition congruence. }
    destruct (p _ _ q) as [v|v]; exists a; split; try (simpl; auto);
      rewrite <- sign_agrees; assumption.
  - assert (q:pairs f (lit a) (lit b)).
    { exists [a;b]. split. exact m. split. repeat constructor.
      intro z. simpl. intuition congruence. }
    destruct (p _ _ q) as [v|v].
    + exists a. split. simpl. auto. rewrite <- sign_agrees. exact v.
    + exists b. split. simpl. auto. rewrite <- sign_agrees. exact v.
  - assert (q:triples f (lit a) (lit b) (lit d)).
    { exists [a;b;d]. split. exact m. split. reflexivity.
      intro z. simpl. intuition congruence. }
    destruct (t _ _ _ q) as [[v|v]|v].
    + exists a. split. simpl. auto. rewrite <- sign_agrees. exact v.
    + exists b. split. simpl. auto. rewrite <- sign_agrees. exact v.
    + exists d. split. simpl. auto. rewrite <- sign_agrees. exact v.
  - exfalso. exact (Nat.nle_succ_diag_l 3 (Nat.le_trans 4 _ 3 (Nat.le_add_r 4 (length rest)) small)).
Qed.
Theorem graph_original : forall f, rows f ->
  forall w, inGraph f w <-> N.models w f.
Proof.
  intros f h w. split. exact (from_graph f w h). exact (to_graph f w).
Qed.

(* Pointwise interpretation of the Python all/any tests on signed rows. *)
Definition pyLit (w:N.Key) (l:N.Lit) := Bool.eqb (w (fst l)) (negb (snd l)).
Definition pyRows (w:N.Key) (f:N.Formula) :=
  forallb (fun c => existsb (pyLit w) c) f.
Lemma py_value : forall w x, pyLit w x = N.value w x.
Proof.
  intros w [i b]. unfold pyLit, N.value. simpl. destruct (w i),b; reflexivity.
Qed.
Theorem py_check : forall w f, pyRows w f = true <-> N.models w f.
Proof.
  intros w f. unfold pyRows. rewrite forallb_forall. split.
  - intros accepted c h. specialize (accepted c h).
    apply existsb_exists in accepted. destruct accepted as [x [m v]].
    exists x. split. exact m. rewrite <- py_value. exact v.
  - intros sat c h. apply existsb_exists. destruct (sat c h) as [x [m v]].
    exists x. split. exact m. rewrite py_value. exact v.
Qed.

(* Low-level Clause = (support, negative positions). Encoding is a
   relation so either bit width is admitted, including the four-limb case. *)
Definition Packed := (N.Key * N.Key)%type.
Definition encoded (width:nat) (c:N.Row) (q:Packed) :=
  forall i b, In (i,b) c <->
     i < width /\ fst q i = true /\ snd q i = b.
Definition test (width:nat) (q:Packed) (w:N.Key) :=
  existsb (fun i => andb (fst q i) (xorb (w i) (snd q i))) (seq 0 width).
Lemma packed_row : forall n c q, encoded n c q ->
  forall w, test n q w = true <-> N.holds w c.
Proof.
  intros n c q enc w. unfold test. rewrite existsb_exists. split.
  - intros [i [m v]]. apply in_seq in m. simpl in m.
    apply andb_true_iff in v. destruct v as [mask value].
    exists (i,snd q i). split.
    + apply (proj2 (enc _ _)). split. exact (proj2 m). split. exact mask. reflexivity.
    + exact value.
  - intros [[i b] [m v]]. apply (proj1 (enc _ _)) in m.
    destruct m as [rng [mask sign]]. exists i. split.
    + apply in_seq. simpl. split. exact (Nat.le_0_l _). exact rng.
    + apply andb_true_iff. split. exact mask. rewrite sign. exact v.
Qed.

Definition core (n:nat) := R.model N.Key Packed (test n).
Theorem packed_list : forall n f cs, Forall2 (encoded n) f cs ->
  forall w, core n cs w <-> N.models w f.
Proof.
  intros n f cs enc. induction enc as [|c q rest tail first other IH]; intro w.
  - split. intros _ d m. contradiction. intros _. exact I.
  - split.
    + intros [v vs] d m. destruct m as [eq|mem].
      * subst d. exact (proj1 (packed_row n c q first w) v).
      * exact (proj1 (IH w) vs d mem).
    + intro sat. split.
      * apply (proj2 (packed_row n c q first w)). apply sat. left. reflexivity.
      * apply (proj2 (IH w)). intros d m. apply sat. right. exact m.
Qed.

Theorem prepare_identity : forall n f cs, rows f -> Forall2 (encoded n) f cs ->
  Joined.Prepared Packed (test n) cs (empty f) (pairs f) (triples f) (fun w => w).
Proof.
  intros n f cs short enc. apply Joined.Original. intro w.
  exact (iff_trans (graph_original f short w) (iff_sym (packed_list n f cs enc w))).
Qed.
Theorem prepare_rewrite : forall n f cs r,
  rows f -> N.justified f r -> Forall2 (encoded n) (N.rewrite r f) cs ->
  Joined.Prepared Packed (test n) cs (empty f) (pairs f) (triples f) (N.expand r).
Proof.
  intros n f cs r short paths enc.
  exact (Joined.Rewritten Packed (test n) cs (empty f) (pairs f) (triples f)
    f r paths (graph_original f short) (packed_list n (N.rewrite r f) cs enc)).
Qed.

(* The inlined final validation checks an extended clause vector. The
   original prefix alone suffices for witness soundness. *)
Fixpoint scan (n:nat) (cs:list Packed) (w:N.Key) :=
  match cs with
  | [] => true
  | q :: rest => if test n q w then scan n rest w else false
  end.
Lemma scan_correct : forall n cs w, scan n cs w = true <-> core n cs w.
Proof.
  intros n cs w. unfold core, R.model. induction cs as [|q cs ih].
  - simpl. split; trivial.
  - simpl. destruct (test n q w) eqn:h.
    + rewrite ih. split. intro v. split. reflexivity. exact v.
      intros [_ v]. exact v.
    + split. discriminate. intros [e _]. discriminate.
Qed.
Lemma scan_prefix : forall n cs extra w, scan n (cs ++ extra) w = true -> scan n cs w = true.
Proof.
  intros n cs extra w. induction cs as [|q qs ih].
  - reflexivity.
  - simpl. destruct (test n q w). exact ih. discriminate.
Qed.
Theorem accepted_key : forall n f cs extra w, Forall2 (encoded n) f cs ->
  scan n (cs ++ extra) w = true -> pyRows w f = true.
Proof.
  intros n f cs extra w enc passed. apply (proj2 (py_check w f)).
  apply (proj1 (packed_list n f cs enc w)).
  exact (proj1 (scan_correct n cs w) (scan_prefix n cs extra w passed)).
Qed.
Theorem expanded_key : forall n f r cs extra w, Forall2 (encoded n) (N.rewrite r f) cs ->
  scan n (cs ++ extra) w = true -> pyRows (N.expand r w) f = true.
Proof.
  intros n f r cs extra w enc passed. apply (proj2 (py_check _ _)).
  apply (proj1 (N.expansion_identity r f w)).
  exact (proj1 (py_check _ _) (accepted_key _ _ _ _ _ enc passed)).
Qed.
Print Assumptions graph_original.
Print Assumptions py_check.
Print Assumptions packed_row.
Print Assumptions packed_list.
Print Assumptions prepare_identity.
Print Assumptions prepare_rewrite.
Print Assumptions accepted_key.
Print Assumptions expanded_key.
End WitnessRef.

(* The extracted control layer can use the prior mathematical contracts.
   No assumption of an already correct SAT/UNSAT callback is needed.
   The explicit agreement premise still needs a concrete execution proof. *)
Module SourceLink.
Module D := SourceDispatch.
Module T := LockLabControl.
Module E := ExtendProof.
Module W := WitnessRef.
Module N := NativeRewrite.
Section Connect.
Variables Node Aux : Type.
Variable f : N.Formula.
Variables n cap bound : nat.
Variables enabled warm flag : bool.
Variable cpp : option (option (option E.Word)).
Variable py : option (option E.Word).
Variable engine : option E.Word.
Variable policy : D.policy.
Variable e : D.log N.Formula.
Definition selected := fst (D.choose N.Formula (option E.Word) f n enabled cpp py e).
Variable row : Joined.Lit -> Joined.Lit -> Prop.
Variable order : Joined.Lit -> nat.
Variable st : Node -> E.State.
Variables free slots : Node -> nat.
Variable well : Node -> Prop.
Variable cs : list W.Packed.
Variable next : Node -> Aux -> Joined.action Node * Aux.
Variable expand : E.Word -> E.Word.
Variable root : Node.
Variable aux : Aux.
Definition original := fun w => N.models w f.
Lemma transport : W.rows f -> forall a,
  T.Correct E.Word (W.inGraph f) a -> T.Correct E.Word original a.
Proof.
  intros rows [k|] h.
  - exact (W.from_graph f k rows h).
  - intros k m. exact (h k (W.to_graph f k m)).
Qed.

Theorem wrapper_handoff :
  W.rows f ->
  (forall v, selected = Some v ->
    Joined.Gate (W.empty f) row (W.pairs f) (W.triples f) order
      (T.Certified E.Word (W.inGraph f) v)) ->
  (selected = None ->
    1 <= n /\ n <= D.limit_for policy /\ length f <= cap /\
    Joined.Prepared W.Packed (W.test n) cs (W.empty f) (W.pairs f) (W.triples f) expand /\
    well root /\
    (forall x, Joined.G W.Packed (W.test n) cs x -> E.Fits (st root) x) /\
    (forall s h, well s -> Joined.Evidence Node W.Packed n bound st free slots well
         (W.test n) cs s (fst (next s h))) /\
    (forall a, T.route Node E.Word Aux free slots bound next (T.Decline E.Word)
        expand root aux = Some a -> engine = a)) ->
  exists payload events, T.Correct E.Word original payload /\
    D.run N.Formula (option E.Word) f n (length f) cap enabled warm flag cpp py engine
          (D.source policy) 0 None e =
    D.Returned N.Formula (option E.Word) (Some (Some payload)) events.
Proof.
  intros rows cert fall.
  apply (D.decision_transfer N.Formula (option E.Word) f n (length f) cap enabled warm
           flag cpp py engine (T.Correct E.Word original) policy e).
  - intros v some. apply (transport rows v).
    pose proof (Joined.gate_correct _ _ _ _ _ _ (cert v some)) as h.
    exact (proj1 (proj2 h)).
  - intros declined.
    destruct (fall declined) as [lo [hi [size [prep [ok [init [step agree]]]]]]].
    split. exact lo. split. exact hi. split. exact size.
    destruct (Joined.composition Node Aux W.Packed n bound st free slots well
       (W.test n) cs next (W.empty f) row (W.pairs f) (W.triples f) order
       (T.Decline E.Word) expand root aux
       (Joined.Refused _ _ _ _ _) (fun _ => conj prep (conj ok (conj init step))))
       as [a [run valid]].
    rewrite (agree a run). exact (transport rows a valid).
Qed.
End Connect.
Print Assumptions transport.
Print Assumptions wrapper_handoff.
End SourceLink.

(* Fallback return provenance. Paths are generated from pre-optimization
   GCC GIMPLE. Unrelated tests are nondeterministic in this projection. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module NegativeApi.
Import ListNotations.
Inductive Build := Unified64 | Unified128 | NativeFast | NativeAdapter.
Inductive Code := CError | CZero | COne.
Inductive Reply := Raised | UNSAT | SAT.
Inductive Event := Invoke | Check (b:bool) | SetTemp (c:Code)
                 | SetError | Move | Finish.
Definition Trace := list Event.
(* A successful execution records whether Engine::solve was invoked and
   which Boolean it actually returned. None at the outer layer is infeasible. *)
Fixpoint exec (path:Trace) (engine:bool) (seen:option bool) (tmp rc:option Code)
    : option (option bool * Code) :=
  match path with
  | [] => None
  | Invoke::t => exec t engine (Some engine) tmp rc
  | Check b::t =>
     match seen with
     | Some v => if Bool.eqb v b then exec t engine seen tmp rc else None
     | None => None end
  | SetTemp c::t => exec t engine seen (Some c) rc
  | SetError::t => exec t engine seen tmp (Some CError)
  | Move::t => exec t engine seen tmp tmp
  | Finish::t => match rc with Some z => Some (seen,z) | None => None end
  end.
Definition run (t:Trace) (b:bool) := exec t b None None None.
Definition correct (r:option (option bool * Code)) : bool :=
  match r with
  | None | Some (_,CError) | Some (Some false,CZero) | Some (Some true,COne) => true
  | _ => false end.
(* Generated program. Adapter passes the underlying status through unchanged.
   It supplies the rewritten formula to its engine. Errors never denote UNSAT. *)
Definition paths (w:Build) : list Trace :=
  match w with
  | Unified64 => [
      [Invoke; Check false; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check false; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check false; SetError; Finish];
      [Invoke; Check true; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check true; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check true; SetError; Finish];
      [SetError; Finish]]
  | Unified128 => [
      [Invoke; Check false; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check false; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check false; SetError; Finish];
      [Invoke; Check true; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check true; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check true; SetError; Finish];
      [SetError; Finish]]
  | NativeFast => [
      [Invoke; Check false; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check false; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check false; SetError; Finish];
      [Invoke; Check true; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check true; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check true; SetError; Finish];
      [SetError; Finish]]
  | NativeAdapter => [
      [Invoke; Check false; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check false; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check false; SetError; Finish];
      [Invoke; Check true; Check false; SetTemp CZero; Move; Finish];
      [Invoke; Check true; Check true; SetTemp COne; Move; Finish];
      [Invoke; Check true; SetError; Finish];
      [SetError; Finish]]
  end.
Definition decode (w:Build) (z:Code) : Reply :=
  match w with
  | Unified64 => match z with CError => Raised | CZero => UNSAT | COne => SAT end
  | Unified128 => match z with CError => Raised | CZero => UNSAT | COne => SAT end
  | NativeFast => match z with CError => Raised | CZero => UNSAT | COne => SAT end
  | NativeAdapter => match z with CError => Raised | CZero => UNSAT | COne => SAT end
  end.
Lemma all_paths : forall w b,
  forallb (fun t => correct (run t b)) (paths w) = true.
Proof. intros w b. destruct w, b; reflexivity. Qed.
Theorem code_origin : forall w t b seen z, In t (paths w) ->
  run t b = Some (seen,z) ->
  match z with CError => True | CZero => seen=Some false | COne => seen=Some true end.
Proof.
  intros w t b seen z incl H.
  pose proof (proj1 (forallb_forall _ _) (all_paths w b) t incl) as ok.
  change (correct (run t b) = true) in ok.
  rewrite H in ok. destruct z, seen as [v|]; try destruct v; simpl in *;
    try discriminate; try reflexivity; exact I.
Qed.
Theorem integer_contract : forall w z, decode w z =
    match z with CError => Raised | CZero => UNSAT | COne => SAT end.
Proof. intros w z. destruct w,z; reflexivity. Qed.
Theorem unsat_origin : forall w t b seen z,
  In t (paths w) -> run t b = Some (seen,z) -> decode w z = UNSAT ->
  z = CZero /\ seen = Some false.
Proof.
  intros w t b seen z path r answer.
  pose proof (code_origin w t b seen z path r) as ok.
  rewrite integer_contract in answer. destruct z; try discriminate.
  split. reflexivity. exact ok.
Qed.
Theorem no_false_negative : forall (possible:Prop) w t b seen z,
  In t (paths w) -> run t b = Some (seen,z) -> decode w z = UNSAT ->
  (possible -> seen = Some false -> False) -> ~ possible.
Proof.
  intros possible w t b seen z p r answer sound live.
  apply (sound live). exact (proj2 (unsat_origin w t b seen z p r answer)).
Qed.
Print Assumptions all_paths.
Print Assumptions code_origin.
Print Assumptions integer_contract.
Print Assumptions unsat_origin.
Print Assumptions no_false_negative.
End NegativeApi.

(* The first two negative exits of search in both combined engines.
   The relation forgets scores and allows any supported ordering. *)
Require Import Coq.Lists.List Coq.Sorting.Permutation Coq.Arith.PeanoNat.
Module NegativeRank.
Module E := ExtendProof.
Definition Clause := (E.Word * E.Word)%type.
Definition Models (cs:list Clause) (x:E.Word) :=
  forall c, In c cs -> E.Holds (fst c) (snd c) x.
Definition Closed (cs:list Clause) (s:E.State) :=
  forall c, In c cs -> forall i, fst c i = true -> exists b, s i = Some b.
Definition Hit (s:E.State) (c:Clause) :=
  exists i b, fst c i = true /\ s i = Some b /\ b <> snd c i.
Definition Unknown (s:E.State) (c:Clause) (i:nat) :=
  fst c i = true /\ s i = None.
Definition Active (cs:list Clause) (s:E.State) (i:nat) :=
  exists c, In c cs /\ ~Hit s c /\ Unknown s c i.
Definition Bits := nat -> Prop.
Definition blank : Bits := fun _ => False.
(* Indexing, diagnostic counters and scoring are erased. *)
Inductive Scan (s:E.State) : list Clause -> Bits -> Bits -> Prop :=
| Finished : forall a, Scan s nil a a
| Satisfied : forall c cs a z,
  Hit s c -> Scan s cs a z -> Scan s (c::cs) a z
| NoRemainder : forall c cs a z,
  (forall i, ~Unknown s c i) -> Scan s cs a z -> Scan s (c::cs) a z
| Accumulate : forall c cs (a z:Bits),
  ~ Hit s c -> Scan s cs (fun i => a i \/ Unknown s c i) z ->
  Scan s (c::cs) a z.

Lemma scan_exact : forall s cs a z, Scan s cs a z ->
  forall i, z i <-> a i \/ Active cs s i.
Proof.
  intros s cs a z h. induction h as
   [a|c cs a z ok step ih|c cs a z gone step ih|c cs a z miss step ih]; intro i.
  - split. intro k. left. exact k.
    intros [k|[d [mem _]]]. exact k. inversion mem.
  - rewrite ih. split.
    + intros [k | [d [mem facts]]]. left. exact k.
      right. exists d. split. right. exact mem. exact facts.
    + intros [k | [d [[eq|mem] [bad rem]]]]. left. exact k.
      subst d. contradiction.
      right. exists d. split. exact mem. split; assumption.
  - rewrite ih. split.
    + intros [k | [d [mem facts]]]. left. exact k.
      right. exists d. split. right. exact mem. exact facts.
    + intros [k | [d [[eq|mem] [bad rem]]]]. left. exact k.
      subst d. exfalso. exact (gone i rem).
      right. exists d. split. exact mem. split; assumption.
  - rewrite ih. split.
    + intros [[k|u] | [d [mem facts]]]. left. exact k.
      right. exists c. split. left. reflexivity. split; assumption.
      right. exists d. split. right. exact mem. exact facts.
    + intros [k | [d [[eq|mem] [bad rem]]]]. left. left. exact k.
      subst d. left. right. exact rem.
      right. exists d. split. exact mem. split; assumption.
Qed.

(* Enumeration can choose any set bit. low(a) is one such choice. *)
Inductive Enumerate : Bits -> list nat -> Prop :=
| Stop : forall (a:Bits), (forall i, ~a i) -> Enumerate a nil
| Write : forall (a:Bits) i tail, a i ->
    Enumerate (fun j => a j /\ i <> j) tail ->
    Enumerate a (i :: tail).
Lemma order_exact : forall a l, Enumerate a l ->
  (forall i, In i l <-> a i) /\ NoDup l.
Proof.
  intros a l run. induction run as [a empty|a i tail yes more [ih nd]].
  - split. intro i. split. intro k. inversion k. intro k. exfalso. exact (empty i k).
    constructor.
  - split.
    + intro j. split. intros [same|mem]. subst j. exact yes.
      exact (proj1 (proj1 (ih j) mem)).
      intro h. destruct (Nat.eq_dec i j) as [eq|ne].
      left. exact eq. right. apply (proj2 (ih j)). split; assumption.
    + constructor. intro k. exact (proj2 (proj1 (ih i) k) eq_refl).
      exact nd.
Qed.
Definition Rank (cs:list Clause) (s:E.State) (order:list nat) :=
  exists a l, Scan s cs blank a /\ Enumerate a l /\ Permutation l order.
Theorem rank_exact : forall cs s order, Rank cs s order ->
  (forall i, In i order <-> Active cs s i) /\ NoDup order.
Proof.
  intros cs s order [a [l [scan [run perm]]]].
  destruct (order_exact _ _ run) as [mem nd]. split.
  - intro i. split.
    + intro h. apply (Permutation_in i (Permutation_sym perm)) in h.
      apply (proj1 (mem i)) in h.
      destruct (proj1 (scan_exact _ _ _ _ scan i) h) as [bot|ok].
      destruct bot. exact ok.
    + intro h. apply (Permutation_in i perm).
      apply (proj2 (mem i)). apply (proj2 (scan_exact _ _ _ _ scan i)).
      right. exact h.
  - exact (Permutation_NoDup perm nd).
Qed.
Theorem fresh : forall cs s order, Rank cs s order ->
  forall i, In i order -> s i = None /\ exists c, In c cs /\ fst c i = true.
Proof.
  intros cs s order r i mem.
  destruct (proj1 (proj1 (rank_exact _ _ _ r) i) mem)
    as [c [hc [_ [bit unk]]]].
  split. exact unk. exists c. split; assumption.
Qed.
Theorem count_bound : forall cs s order n, Rank cs s order ->
  (forall c, In c cs -> forall i, fst c i = true -> i < n) ->
  length order <= n.
Proof.
  intros cs s order n r bound.
  assert (incl order (seq 0 n)) as included.
  { intros i h. destruct (fresh _ _ _ r i h) as [_ [c [inC yes]]].
    apply in_seq. split. apply Nat.le_0_l. exact (bound c inC i yes). }
  pose proof (NoDup_incl_length (proj2 (rank_exact _ _ _ r)) included) as le.
  rewrite seq_length in le. exact le.
Qed.

(* Every clause appended by add contributes to used. *)
Inductive Registered : list Clause -> Bits -> Prop :=
| Init : Registered nil blank
| Append : forall cs (u:Bits) (c:Clause), Registered cs u ->
    Registered (cs ++ c::nil) (fun i => u i \/ fst c i = true).
Theorem used_closed : forall cs u s, Registered cs u ->
  (forall i, u i -> exists b, s i = Some b) -> Closed cs s.
Proof.
  intros cs u s run. induction run as [|cs u c prev ih].
  - intros _ d empty. inversion empty.
  - intros all d mem j bit. apply in_app_or in mem. destruct mem as [mem|[eq|nilmem]].
    + exact (ih (fun i h => all i (or_introl h)) d mem j bit).
    + subst d. apply all. right. exact bit.
    + inversion nilmem.
Qed.
Theorem zero_remainder : forall cs s,
  Closed cs s \/ Rank cs s nil -> forall i, ~Active cs s i.
Proof.
  intros cs s [closed|rank] i.
  - intros [c [mem [_ [bit no]]]]. destruct (closed c mem i bit) as [b yes].
    rewrite yes in no. discriminate.
  - intro act. pose proof (proj2 (proj1 (rank_exact _ _ _ rank) i) act) as nope.
    inversion nope.
Qed.
Lemma observed : forall s cs a z, Scan s cs a z ->
  forall c, In c cs -> forall i, Unknown s c i -> Hit s c \/ ~Hit s c.
Proof.
  intros s cs a z h. induction h as
   [a|d cs a z ok step ih|d cs a z gone step ih|d cs a z miss step ih].
  - intros c nope. inversion nope.
  - intros c [eq|mem] i rem. subst c. left. exact ok. exact (ih c mem i rem).
  - intros c [eq|mem] i rem. subst c. exfalso. exact (gone i rem). exact (ih c mem i rem).
  - intros c [eq|mem] i rem. subst c. right. exact miss. exact (ih c mem i rem).
Qed.
Lemma zero_fill : forall cs s x,
  Closed cs s \/ Rank cs s nil -> Models cs x -> E.Fits s x -> Models cs (E.Stored s).
Proof.
  intros cs s x stop model fits c mem.
  destruct (model c mem) as [i [use good]].
  destruct (s i) as [b|] eqn:k.
  - exists i. split. exact use. unfold E.Stored. rewrite k.
    rewrite <- (fits i b k). exact good.
  - pose proof (zero_remainder cs s stop i) as none.
    destruct stop as [closed|[a [l [scan _]]]].
    + destruct (closed c mem i use) as [b yes]. rewrite yes in k. discriminate.
    + destruct (observed _ _ _ _ scan c mem i (conj use k)) as [h|miss].
      * destruct h as [j [b [bit [fixed sat]]]]. exists j. split. exact bit.
        unfold E.Stored. rewrite fixed. exact sat.
      * exfalso. apply none. exists c. split. exact mem.
        split. exact miss. split; assumption.
Qed.
Theorem rejection : forall cs s, ~Models cs (E.Stored s) ->
  (Closed cs s \/ Rank cs s nil) -> forall x, Models cs x -> E.Fits s x -> False.
Proof.
  intros cs s rejected stop x model fits.
  exact (rejected (zero_fill cs s x stop model fits)).
Qed.
Print Assumptions scan_exact.
Print Assumptions rank_exact.
Print Assumptions fresh.
Print Assumptions count_bound.
Print Assumptions used_closed.
Print Assumptions zero_fill.
Print Assumptions rejection.
End NegativeRank.

(* Consequences emitted by the two extraction loops and the optional Native
   pair trial. This is a finite-execution relation, independent of order. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module NegativeInitial.
Module E := ExtendProof.
Module W := WitnessRef.
Definition Formula := list W.Packed.
Definition Eq := (E.Word * bool)%type.
Definition eqs_ok n (es:list Eq) w := forall m b, In (m,b) es -> E.Dot n m w = b.
Definition pin (i:nat) : E.Word := fun j => Nat.eqb j i.
Definition third (z:option nat) (x:E.Word) :=
  match z with Some k => x k | None => false end.
Definition tail (z:option nat) : E.Word :=
  match z with Some k => pin k | None => fun _ => false end.
Definition mask i j z := E.Sum (E.Sum (pin i) (pin j)) (tail z).
Definition coords (i j:nat) (z:option nat) (x:E.Word) := (x i,x j,third z x).
Definition inside (n i j:nat) (z:option nat) :=
  i<n /\ j<n /\ match z with None => True | Some k => k<n end.
Lemma bit_dot : forall n i x, i<n -> E.Dot n (pin i) x = x i.
Proof.
  intros n i x h. apply E.dot_singleton. exact h. apply Nat.eqb_refl.
  intros k neq. apply Nat.eqb_neq. exact neq.
Qed.
Lemma mask_dot : forall n i j z x, inside n i j z ->
  E.Dot n (mask i j z) x = xorb (xorb (x i) (x j)) (third z x).
Proof.
  intros n i j z x [a [b c]]. unfold mask.
  rewrite E.dot_sum, E.dot_sum, (bit_dot n i x a), (bit_dot n j x b).
  destruct z as [k|].
  - simpl in c. unfold tail. rewrite (bit_dot n k x c). reflexivity.
  - assert (d:E.Dot n (tail None) x=false).
    { clear a b c. induction n. reflexivity. change (xorb (E.Dot n (tail None) x) false=false). rewrite IHn. reflexivity. }
    rewrite d. reflexivity.
Qed.
Lemma matching : forall i j z x y, coords i j z x = coords i j z y ->
  forall t, mask i j z t = true -> x t = y t.
Proof.
  intros i j z x y h t m. unfold coords in h. injection h as a b c.
  unfold mask, E.Sum, pin in m.
  destruct (Nat.eq_dec t i) as [ti|ti]. rewrite ti. exact a.
  destruct (Nat.eq_dec t j) as [tj|tj]. rewrite tj. exact b.
  rewrite (proj2 (Nat.eqb_neq t i) ti),(proj2 (Nat.eqb_neq t j) tj) in m.
  destruct z as [k|]. unfold tail,pin in m.
  destruct (Nat.eq_dec t k) as [tk|tk]. rewrite tk. exact c.
  rewrite (proj2 (Nat.eqb_neq t k) tk) in m. discriminate. discriminate.
Qed.
Lemma member : forall n cs w c, W.core n cs w -> In c cs -> W.test n c w=true.
Proof.
  intros n cs. induction cs as [|a cs ih]; intros w c good h.
  - contradiction.
  - destruct good as [one rest]. destruct h as [e|m].
    subst c. exact one. exact (ih w c rest m).
Qed.
Lemma append_one : forall n cs w c, W.core n cs w -> W.test n c w=true ->
  W.core n (cs++[c]) w.
Proof.
  intros n cs. induction cs as [|a cs ih]; intros w c ok add.
  - split. exact add. exact I.
  - destruct ok as [one rest]. split. exact one. exact (ih w c rest add).
Qed.
Lemma witnessed : forall n m bad w, W.test n (m,bad) w = true <->
  exists t, t<n /\ m t=true /\ w t <> bad t.
Proof.
  intros n m bad w. unfold W.test. rewrite existsb_exists. split.
  - intros [t [seq sat]]. apply in_seq in seq.
    apply andb_true_iff in sat. destruct sat as [mem neq].
    exists t. split. exact (proj2 seq). split. exact mem.
    intro h. simpl in neq. rewrite h in neq. destruct (bad t); discriminate.
  - intros [t [bound [mem neq]]]. exists t. split. apply in_seq. split.
    apply Nat.le_0_l. exact bound. apply andb_true_iff. split. exact mem.
    simpl. destruct (w t), (bad t); try reflexivity; contradiction.
Qed.

(* Inserting a word ORs a singleton into the table. No ordering or
   distinctness of rows or completeness of the sort is needed for soundness. *)
Definition Pattern := (bool*bool*bool)%type.
Inductive Gather (ds:Formula) i j z : (Pattern->Prop)->Prop :=
| Zero : Gather ds i j z (fun _ => False)
| Insert : forall seen bad, Gather ds i j z seen -> In (mask i j z,bad) ds ->
  Gather ds i j z (fun p => seen p \/ coords i j z bad=p).
Lemma no_forbidden : forall n ds i j z seen,
  Gather ds i j z seen -> forall w, W.core n ds w -> ~ seen (coords i j z w).
Proof.
  intros n ds i j z seen trace. induction trace as [|seen bad tr ih mem].
  - intros w good h. exact h.
  - intros w good [earlier|now]. exact (ih w good earlier).
    apply (member n ds w _ good) in mem. apply witnessed in mem.
    destruct mem as [t [_ [yes no]]]. apply no. symmetry.
    exact (matching i j z bad w now t yes).
Qed.
Definition required (z:option nat) (b:bool) (seen:Pattern->Prop) :=
  match z,b with
  | Some _,true => (* 0x69 *)
    seen (false,false,false) /\ seen (true,true,false) /\
    seen (true,false,true) /\ seen (false,true,true)
  | Some _,false => (* 0x96 *)
    seen (true,false,false) /\ seen (false,true,false) /\
    seen (false,false,true) /\ seen (true,true,true)
  | None,true => seen (false,false,false) /\ seen (true,true,false) (* 9 *)
  | None,false => seen (true,false,false) /\ seen (false,true,false) (* 6 *)
  end.
Theorem parity_group : forall n ds i j z seen b, inside n i j z ->
  Gather ds i j z seen -> required z b seen ->
  forall w, W.core n ds w -> E.Dot n (mask i j z) w=b.
Proof.
  intros n ds i j z seen b bounds trace table w good.
  pose proof (no_forbidden n ds i j z seen trace w good) as no.
  rewrite (mask_dot n i j z w bounds). unfold coords in no.
  destruct z as [k|]; simpl in no,table |- *.
  - destruct b; destruct table as [a [c [d e]]];
      destruct (w i), (w j), (w k); try reflexivity; exfalso; apply no; assumption.
  - destruct b; destruct table as [a c];
      destruct (w i), (w j); try reflexivity; exfalso; apply no; assumption.
Qed.

(* Each binary addition has two forbidden parents differing at one bit. *)
Definition Parents (ds:Formula) (m bad:E.Word) (r:nat) :=
  forall b:bool, exists wide p:E.Word, In (wide,p) ds /\
    p r=b /\ (forall t, wide t=true -> t<>r -> m t=true /\ bad t=p t).

(* Resolve a pair of occupied slots. This works despite duplicates or any
   reordering. The child drops r, and its bad mask copies the other slots. *)
Lemma table_origin : forall ds i j z seen, Gather ds i j z seen ->
  forall p, seen p -> exists bad, In (mask i j z,bad) ds /\ coords i j z bad=p.
Proof.
  intros ds i j z seen g. induction g as [|seen bad old ih mem].
  - intros p h. contradiction.
  - intros p [before|now]. exact (ih p before).
    exists bad. split. exact mem. exact now.
Qed.
Theorem table_parents : forall ds i j z seen (m bad:E.Word) r,
  Gather ds i j z seen -> mask i j z r=true ->
  (forall t, mask i j z t=true -> t<>r -> m t=true) ->
  (forall b:bool, seen (coords i j z (fun t => if Nat.eq_dec t r then b else bad t))) ->
  Parents ds m bad r.
Proof.
  intros ds i j z seen m bad r g active remains both b.
  destruct (table_origin ds i j z seen g _ (both b)) as [p [mem index]].
  exists (mask i j z),p. split. exact mem.
  pose proof (matching i j z _ _ index) as mp. split.
  - rewrite (mp r active). destruct (Nat.eq_dec r r). reflexivity. contradiction.
  - intros t wide other. split. exact (remains t wide other).
    rewrite (mp t wide). destruct (Nat.eq_dec t r). contradiction. reflexivity.
Qed.

Theorem resolved : forall n ds m bad r, Parents ds m bad r ->
  forall w, W.core n ds w -> W.test n (m,bad) w=true.
Proof.
  intros n ds m bad r parents w good.
  destruct (parents (w r)) as [wide [p [mem [pr other]]]].
  apply (member n ds w _ good) in mem. apply witnessed in mem.
  destruct mem as [t [bound [yes diff]]].
  destruct (Nat.eq_dec t r) as [e|e].
  - subst t. exfalso. apply diff. symmetry. exact pr.
  - destruct (other t yes e) as [m1 p1]. apply witnessed.
    exists t. split. exact bound. split. exact m1. rewrite p1. exact diff.
Qed.
Inductive Extract (n:nat) (cs:Formula) : Formula -> list Eq -> Prop :=
| EmptyExtract : Extract n cs cs []
| AddPair : forall ds es m bad r, Extract n cs ds es -> Parents ds m bad r ->
    Extract n cs (ds++[(m,bad)]) es
| AddParity : forall ds es i j z seen b, Extract n cs ds es -> inside n i j z ->
    Gather ds i j z seen -> required z b seen ->
    Extract n cs ds (es++[(mask i j z,b)]).
Theorem extract_sound : forall n cs ds es, Extract n cs ds es ->
  forall w, W.core n cs w -> W.core n ds w /\ eqs_ok n es w.
Proof.
  intros n cs ds es steps. induction steps as [|ds es m bad r run ih par|ds es i j z seen b run ih inside' gather table].
  - intros w h. split. exact h. intros m b mem. contradiction.
  - intros w h. destruct (ih w h) as [good eq]. split.
    apply append_one. exact good. exact (resolved n ds m bad r par w good). exact eq.
  - intros w h. destruct (ih w h) as [good eq]. split. exact good.
    intros m v mem. apply in_app_iff in mem. destruct mem as [original|[added|absurd]].
    + exact (eq m v original).
    + injection added as e1 e2. subst m v. exact (parity_group n ds i j z seen b inside' gather table w good).
    + contradiction.
Qed.

(* Native matched pair trial. Trial is the model-preservation direction of
   the separately checked propagation contract. None denotes a conflict. *)
Definition Trial n cs s (i:nat) (u:bool) (answer:option E.State) :=
  forall w:E.Word, W.core n cs w -> E.Fits s w -> w i=u ->
    match answer with None => False | Some t => E.Fits t w end.
Inductive Impossible n cs s (i:nat) (u:bool) : Prop :=
| Direct : Trial n cs s i u None -> Impossible n cs s i u
| Both : forall a j, Trial n cs s i u (Some a) ->
    Trial n cs a j false None -> Trial n cs a j true None ->
    Impossible n cs s i u.
Lemma impossible_sound : forall n cs s i u, Impossible n cs s i u ->
  forall w, W.core n cs w -> E.Fits s w -> w i <> u.
Proof.
  intros n cs s i u bad w good fits wi. destruct bad as [no|a j ok l r].
  - exact (no w good fits wi).
  - destruct (w j) eqn:v.
    + exact (r w good (ok w good fits wi) v).
    + exact (l w good (ok w good fits wi) v).
Qed.
Definition Two (n i j:nat) (u zero:bool) (m bad:E.Word) :=
  i<n /\ j<n /\ m i=true /\ m j=true /\ bad i=u /\ bad j=zero.
Lemma one_failed : forall n cs s i u a j zero m bad,
  Trial n cs s i u (Some a) -> Trial n cs a j zero None ->
  Two n i j u zero m bad ->
  forall w, W.core n cs w -> E.Fits s w -> W.test n (m,bad) w=true.
Proof.
  intros n cs s i u a j zero m bad ok no [li [lj [mi [mj [bi bj]]]]] w good fits.
  apply witnessed. destruct (Bool.bool_dec (w i) u) as [wi|wi].
  - exists j. split. exact lj. split. exact mj. rewrite bj.
    intro wj. exact (no w good (ok w good fits wi) wj).
  - exists i. split. exact li. split. exact mi. rewrite bi. exact wi.
Qed.
(* The read-only probes, the budgets, and paths that return SAT can be
   erased when analysing possible negative outcomes. *)
Inductive PairPass (n:nat) : Formula -> E.State -> option (Formula*E.State) -> Prop :=
| HandOff : forall cs s, PairPass n cs s (Some (cs,s))
| AddProbe : forall cs s i u a j zero m bad out,
    Trial n cs s i u (Some a) -> Trial n cs a j zero None ->
    Two n i j u zero m bad ->
    PairPass n (cs++[(m,bad)]) s out -> PairPass n cs s out
| ForceOther : forall cs s i u t out, Impossible n cs s i u ->
    Trial n cs s i (negb u) (Some t) ->
    PairPass n cs t out -> PairPass n cs s out
| BothDead : forall cs s i u, Impossible n cs s i u ->
    Trial n cs s i (negb u) None -> PairPass n cs s None.
Theorem pairpass : forall n cs s out, PairPass n cs s out ->
  forall w, W.core n cs w -> E.Fits s w ->
  match out with None => False | Some (ds,t) => W.core n ds w /\ E.Fits t w end.
Proof.
  intros n cs s out pp. induction pp as
    [cs s|cs s i u a j zero m bad out ok no two tr ih|
     cs s i u t out dead opposite tr ih|cs s i u dead opposite];
     intros w good fits.
  - split. exact good. exact fits.
  - apply ih. apply append_one. exact good.
    exact (one_failed n cs s i u a j zero m bad ok no two w good fits). exact fits.
  - apply ih. exact good. apply (opposite w good fits).
    pose proof (impossible_sound n cs s i u dead w good fits) as h.
    destruct (w i),u; try reflexivity; contradiction.
  - apply (opposite w good fits).
    pose proof (impossible_sound n cs s i u dead w good fits) as h.
    destruct (w i),u; try reflexivity; contradiction.
Qed.
Print Assumptions no_forbidden.
Print Assumptions parity_group.
Print Assumptions table_parents.
Print Assumptions extract_sound.
Print Assumptions impossible_sound.
Print Assumptions one_failed.
Print Assumptions pairpass.
End NegativeInitial.

(* NegativeReduce: partial correctness of the algebra callback used by
   both fallback engines. A trace records mask operations, not evidence
   that a rejection or a reported unit is semantically justified. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Module NegativeReduce.
Import ExtendProof.
Definition Zero : Word := fun _ => false.
Definition Zeros (m : Word) := forall i, m i = false.
Definition Put {A:Type} (t:nat -> A) (i:nat) (a:A) :=
  fun j => if Nat.eq_dec j i then a else t j.
Lemma same {A} (t:nat -> A) i a : Put t i a i = a.
Proof. unfold Put. destruct (Nat.eq_dec i i); [reflexivity|contradiction]. Qed.
Lemma other {A} (t:nat -> A) i j a : j <> i -> Put t i a j = t j.
Proof. intros h. unfold Put. destruct (Nat.eq_dec j i); [contradiction|reflexivity]. Qed.
Definition bit i : Word := Put Zero i true.
Definition drop (p:Word) (i:nat) := Sum p (bit i).
Definition Table := nat -> option (Word*bool).
Definition pivot (t:Table) : Word :=
  fun i => match t i with Some _ => true | None => false end.
Definition High (n i:nat) (m:Word) :=
  i<n /\ m i=true /\ forall j, m j=true -> j<=i.
Definition Low i (m:Word) :=
  m i=true /\ forall j, m j=true -> i<=j.
Definition OpenRow (s:State) (m:Word) :=
  forall i, m i=true -> s i=None.
Definition Eqn := (Word*bool)%type.
Definition Solves n (eqs:list Eqn) (x:Word) :=
  forall a b, In (a,b) eqs -> Dot n a x=b.
Section Machine.
Variable n:nat.
Variable s:State.

(* At a fresh pivot the all-zero sentinel is replaced by a nonzero
   row. The RHS and pivot masks are represented by the same slot. *)
Inductive Insert (t:Table) : Word -> bool -> option Table -> Prop :=
| Redundant : forall m, Zeros m -> Insert t m false (Some t)
| Inconsistent : forall m, Zeros m -> Insert t m true None
| Save : forall m b i, High n i m -> t i=None ->
    Insert t m b (Some (Put t i (Some (m,b))))
| Eliminate : forall m b i a c out, High n i m -> t i=Some (a,c) ->
    Insert t (Sum m a) (xorb b c) out -> Insert t m b out.
Inductive Build : list Eqn -> Table -> option Table -> Prop :=
| EndRows : forall t, Build nil t (Some t)
| Clash : forall m b rest t,
    Insert t (Remaining s m) (xorb b (Dot n m (Stored s))) None ->
    Build ((m,b)::rest) t None
| Continue : forall m b rest t u out,
    Insert t (Remaining s m) (xorb b (Dot n m (Stored s))) (Some u) ->
    Build rest u out -> Build ((m,b)::rest) t out.

(* Implications here allow the structural proof to cover even an
   inconsistent system. P is the set of compatible solutions. *)
Variable P : Word -> Prop.
Definition Safe t := forall i m b, (t:Table) i=Some (m,b) ->
  High n i m /\ OpenRow s m /\ (forall x, P x -> Dot n m x=b).
Definition Verdict (u:option Table) :=
  match u with Some t => Safe t | None => forall x, P x -> False end.

Lemma insert_sound : forall t m b out, Insert t m b out ->
  Safe t -> OpenRow s m -> (forall x, P x -> Dot n m x=b) -> Verdict out.
Proof.
  intros t m b out tr. induction tr as
    [m z|m z|m b i hi free|m b i a c out hi read step ih]; intros inv op eq.
  - exact inv.
  - intros x h. pose proof (eq x h) as e. rewrite (dot_zero n m x z) in e.
    discriminate.
  - intros j a c read. destruct (Nat.eq_dec j i) as [e|e].
    + subst j. rewrite same in read. inversion read; subst. auto.
    + rewrite other in read by exact e. exact (inv j a c read).
  - destruct (inv i a c read) as [_ [openA sound]].
    apply ih. exact inv.
    + intros j atj. unfold Sum in atj.
      destruct (m j) eqn:M. exact (op j M).
      destruct (a j) eqn:A. exact (openA j A). discriminate.
    + intros x h. rewrite dot_sum, (eq x h), (sound x h). reflexivity.
Qed.
Lemma build_sound : forall eqs t out, Build eqs t out ->
  Safe t -> (forall x, P x -> Fits s x /\ Solves n eqs x) -> Verdict out.
Proof.
  intros eqs t out tr. induction tr as
    [t|m b rest t ins|m b rest t u out ins tr ih]; intros inv hx.
  - exact inv.
  - apply (insert_sound _ _ _ _ ins inv).
    + intros i hit. unfold Remaining in hit. destruct (s i); [discriminate|reflexivity].
    + intros x h. destruct (hx x h) as [fits a]. rewrite (dot_substitute n s m x fits).
      rewrite (a m b (or_introl eq_refl)). reflexivity.
  - apply ih.
    + apply (insert_sound _ _ _ _ ins inv).
      * intros i hit. unfold Remaining in hit. destruct (s i); [discriminate|reflexivity].
      * intros x h. destruct (hx x h) as [fits a]. rewrite (dot_substitute n s m x fits).
        rewrite (a m b (or_introl eq_refl)). reflexivity.
    + intros x h. destruct (hx x h) as [fits a]. split. exact fits.
      intros u' c hit. apply a. right. exact hit.
Qed.


Definition Delta (a v x:Word) := xorb (Dot n a x) (Dot n a v).
Lemma delta_sum : forall a b v x,
  Delta (Sum a b) v x=xorb (Delta a v x) (Delta b v x).
Proof.
  intros. unfold Delta. repeat rewrite dot_sum.
  destruct (Dot n a x), (Dot n b x), (Dot n a v), (Dot n b v); reflexivity.
Qed.
Lemma single : forall i x, i<n -> Dot n (bit i) x=x i.
Proof.
  intros i x bound. apply dot_singleton. exact bound. apply same.
  intros j diff. unfold bit. rewrite other by exact diff. reflexivity.
Qed.
Definition Coeff := nat -> Word.
Inductive Fold (c:Coeff) : Word -> Word -> Word -> Prop :=
| FoldDone : forall p d, Zeros p -> Fold c p d d
| FoldStep : forall p d i u, Low i p ->
    Fold c (drop p i) (Sum d (c i)) u -> Fold c p d u.
Lemma fold_sound : forall c p d u, Fold c p d u ->
  forall v x, (forall j, p j=true -> j<n /\ x j=xorb (v j) (Dot n (c j) x)) ->
  Dot n u x=xorb (Dot n d x) (Delta p v x).
Proof.
  intros c p d u tr. induction tr as [p d e|p d i u [hit low] tr ih]; intros v x hx.
  - unfold Delta. rewrite (dot_zero n p x e),(dot_zero n p v e).
    destruct (Dot n d x); reflexivity.
  - destruct (hx i hit) as [bound affine].
    rewrite (ih v x).
    + rewrite dot_sum. unfold drop. rewrite delta_sum.
      unfold Delta at 2. rewrite (single i x bound), (single i v bound), affine.
      destruct (Dot n d x), (Dot n (c i) x), (Delta p v x), (v i); reflexivity.
    + intros j h. apply hx. unfold drop, Sum, bit in h.
      destruct (Nat.eq_dec j i) as [e|e].
      * subst j. exact hit.
      * rewrite other in h by exact e. destruct (p j); [reflexivity|discriminate].
Qed.
Lemma vanish : forall k a x, (forall i, a i=true -> x i=false) -> Dot k a x=false.
Proof.
  induction k as [|k ih]; intros a x hx. reflexivity.
  simpl. rewrite (ih a x hx). destruct (a k) eqn:e.
  - rewrite (hx k e). reflexivity.
  - reflexivity.
Qed.


Definition sub (t:Table) (r:Word) : Word := fun j => andb (r j) (pivot t j).
(* r XOR (r AND pivots) is r AND NOT pivots. *)
Definition initial (t:Table) (r:Word) := Sum r (sub t r).
Lemma initial_exact : forall t r j, initial t r j=andb (r j) (negb (pivot t j)).
Proof. intros. unfold initial, Sum, sub. destruct (r j), (pivot t j); reflexivity. Qed.
Definition Done (t:Table) (l:Word) i := pivot t i=true /\ l i=false.
Definition Inv (t:Table) (l:Word) (c:Coeff) (v u:Word) :=
  (forall i, Done t l i -> forall x, P x -> x i=xorb (v i) (Dot n (c i) x)) /\
  (forall i, ~ Done t l i -> v i=Stored s i) /\
  (forall i, u i=true -> Done t l i /\ Zeros (c i)).
Lemma tail_spec : forall i m, High n i m -> forall j, drop m i j=true ->
    m j=true /\ j<i.
Proof.
  intros i m [_ [hi top]] j hit. unfold drop, Sum, bit in hit.
  destruct (Nat.eq_dec j i) as [e|e].
  - subst j. rewrite same,hi in hit. discriminate.
  - rewrite other in hit by exact e. destruct (m j) eqn:p; [|discriminate].
    split. reflexivity. destruct (proj1 (Nat.lt_eq_cases j i) (top j p)); [assumption|contradiction].
Qed.


Definition vote (v:Word) i (m:Word) b :=
  orb (v i) (xorb b (Dot n (drop m i) v)).
Lemma affine : forall t l c v u i m b d,
  Safe t -> Inv t l c v u -> Low i l -> t i=Some (m,b) ->
  Fold c (sub t (drop m i)) (initial t (drop m i)) d ->
  forall x, P x -> x i=xorb (vote v i m b) (Dot n d x).
Proof.
  intros t l c v u i m b d safe [ready [unset units]] [li least] read folded x hx.
  destruct (safe i m b read) as [top [op sat]].
  destruct top as [bound [hit boundm]]. pose proof (conj bound (conj hit boundm)) as hi.
  assert (iv:v i=false).
  { rewrite unset.
    - unfold Stored. rewrite (op i hit). reflexivity.
    - intros [_ h]. rewrite li in h. discriminate. }
  assert (z:Dot n (initial t (drop m i)) v=false).
  { apply vanish. intros j h. rewrite initial_exact in h.
    apply andb_true_iff in h. destruct h as [tail np].
    rewrite unset.
    - unfold Stored. rewrite (op j (proj1 (tail_spec i m hi j tail))). reflexivity.
    - intros [p _]. rewrite p in np. discriminate. }
  assert (aff:Dot n d x=xorb (Dot n (initial t (drop m i)) x)
                          (Delta (sub t (drop m i)) v x)).
  { apply (fold_sound _ _ _ _ folded v x). intros j h.
    unfold sub in h. apply andb_true_iff in h. destruct h as [tail p].
    destruct (tail_spec i m hi j tail) as [_ lower]. split.
    - exact (Nat.lt_trans _ _ _ lower bound).
    - apply ready. split. exact p. destruct (l j) eqn:lj.
      + exfalso. exact (Nat.lt_irrefl j (Nat.lt_le_trans _ _ _ lower (least j lj))).
      + reflexivity.
      + exact hx. }
  assert (dep : Dot n d x=Delta (drop m i) v x).
  { assert (a: Delta (initial t (drop m i)) v x = Dot n (initial t (drop m i)) x).
    { unfold Delta. rewrite z. destruct (Dot n (initial t (drop m i)) x); reflexivity. }
    rewrite aff, <- a. unfold initial. rewrite delta_sum.
    destruct (Delta (drop m i) v x), (Delta (sub t (drop m i)) v x); reflexivity. }
  unfold vote. rewrite dep. unfold Delta.
  assert (tail:Dot n (drop m i) x = xorb b (x i)).
  { unfold drop. rewrite dot_sum,(single i x bound),(sat x hx). reflexivity. }
  rewrite tail,iv. destruct b, (x i), (Dot n (drop m i) v); reflexivity.
Qed.


Lemma sweep_step : forall t l c v u i m b d zero,
  Safe t -> Inv t l c v u -> Low i l -> t i=Some (m,b) ->
  Fold c (sub t (drop m i)) (initial t (drop m i)) d ->
  (zero=true <-> Zeros d) ->
  Inv t (drop l i) (Put c i d) (Put v i (vote v i m b)) (Put u i (orb (u i) zero)).
Proof.
  intros t l c v u i m b d zero safe inv lo read folded cond.
  pose proof (affine t l c v u i m b d safe inv lo read folded) as a.
  destruct inv as [ready [unset units]]. destruct lo as [hit lower].
  assert (now:Done t (drop l i) i).
  { unfold Done, pivot, drop, Sum, bit. rewrite read,same,hit. auto. }
  assert (before:~Done t l i). { intros [_ h]. rewrite hit in h. discriminate. }
  assert (stay:forall j, j<>i -> (Done t (drop l i) j <-> Done t l j)).
  { intros j ne. unfold Done, drop, Sum, bit. rewrite other by exact ne.
    unfold Zero. destruct (l j); simpl; split; trivial. }
  split.
  - intros j seen x hx. destruct (Nat.eq_dec j i) as [e|ne].
    + subst j. rewrite !same. exact (a x hx).
    + rewrite !other by exact ne. apply ready. apply (proj1 (stay j ne)). exact seen.
      exact hx.
  - split.
    + intros j notseen. destruct (Nat.eq_dec j i) as [e|ne].
      * subst j. contradiction.
      * rewrite other by exact ne. apply unset. intro h. apply notseen.
        exact (proj2 (stay j ne) h).
    + intros j set. destruct (Nat.eq_dec j i) as [e|ne].
      * subst j. rewrite same in set. rewrite same. split. exact now.
        apply orb_true_iff in set. destruct set as [old|new].
        -- exfalso. exact (before (proj1 (units i old))).
        -- exact (proj1 cond new).
      * rewrite other in set by exact ne. rewrite other by exact ne.
        destruct (units j set) as [prev emp]. split. apply (proj2 (stay j ne)).
        exact prev. exact emp.
Qed.


Definition output (u v:Word) : State :=
  fun i => if u i then Some (v i) else None.
Inductive Sweep (t:Table) : Word -> Coeff -> Word -> Word -> State -> Prop :=
| Last : forall l c v u, Zeros l -> Sweep t l c v u (output u v)
| Process : forall l c v u i m b d zero result,
    Low i l -> t i=Some (m,b) ->
    Fold c (sub t (drop m i)) (initial t (drop m i)) d ->
    (zero=true <-> Zeros d) ->
    Sweep t (drop l i) (Put c i d) (Put v i (vote v i m b))
       (Put u i (orb (u i) zero)) result ->
    Sweep t l c v u result.
Definition Result (t:State) :=
  (forall i b, t i=Some b -> i<n /\ s i=None) /\
  (forall x, P x -> Fits t x).
Lemma sweep_sound : forall t l c v u res, Sweep t l c v u res ->
  Safe t -> Inv t l c v u -> Result res.
Proof.
  intros t l c v u res tr.
  induction tr as [l c v u e|l c v u i m b d zero result lo read scan cond step ih];
    intros safe inv.
  - destruct inv as [ready [_ units]]. split.
    + intros i b h. unfold output in h. destruct (u i) eqn:set; [|discriminate].
      destruct (units i set) as [[p _] _]. unfold pivot in p.
      destruct (t i) as [[m a]|] eqn:read; [|discriminate].
      destruct (safe i m a read) as [[bound [hit top]] [op eq]].
      split. exact bound. exact (op i hit).
    + intros x px i b h. unfold output in h.
      destruct (u i) eqn:set; [|discriminate].
      destruct (units i set) as [done empty]. injection h as h.
      rewrite (ready i done x px), (dot_zero n (c i) x empty),h.
      destruct b; reflexivity.
  - apply ih. exact safe.
    exact (sweep_step t l c v u i m b d zero safe inv lo read scan cond).
Qed.
Inductive Run (eqs:list Eqn) : option State -> Prop :=
| Reject : Build eqs (fun _=>None) None -> Run eqs None
| ReturnUnits : forall t res, Build eqs (fun _=>None) (Some t) ->
    Sweep t (pivot t) (fun _ => Zero) (Stored s) Zero res -> Run eqs (Some res).
Lemma whole : forall eqs out, Run eqs out ->
  (forall x, P x -> Fits s x /\ Solves n eqs x) ->
  match out with None => forall x, P x -> False | Some u => Result u end.
Proof.
  intros eqs out tr hp. assert (emp:Safe (fun _ => None)).
  { intros i m b h. discriminate. }
  destruct tr as [build|t res build sweep].
  - exact (build_sound _ _ _ build emp hp).
  - apply (sweep_sound _ _ _ _ _ _ sweep (build_sound _ _ _ build emp hp)).
    split.
    + intros i [a b]. rewrite a in b. discriminate.
    + split. intros i h. reflexivity. intros i h. discriminate.
Qed.
End Machine.
Theorem reduce_sound : forall n s eqs out, Run n s eqs out ->
  forall x, Fits s x -> Solves n eqs x ->
    match out with None => False | Some t => Fits t x end.
Proof.
  intros n s eqs out tr x fits eq.
  pose proof (whole n s (fun w => Fits s w /\ Solves n eqs w) eqs out tr (fun _ h => h)) as ok.
  destruct out as [u|].
  - exact (proj2 ok x (conj fits eq)).
  - exact (ok x (conj fits eq)).
Qed.
Theorem reduce_bounds : forall n s eqs t, Run n s eqs (Some t) ->
   forall i b, t i=Some b -> i<n /\ s i=None.
Proof.
  intros n s eqs t tr.
  exact (proj1 (whole n s (fun w => Fits s w /\ Solves n eqs w) eqs (Some t) tr (fun _ h => h))).
Qed.
Theorem reduce_fresh : forall n s eqs t, Run n s eqs (Some t) ->
   forall i b, t i=Some b -> s i=None.
Proof. intros n s eqs t tr i b hit. exact (proj2 (reduce_bounds n s eqs t tr i b hit)). Qed.
Print Assumptions insert_sound.
Print Assumptions build_sound.
Print Assumptions fold_sound.
Print Assumptions affine.
Print Assumptions sweep_step.
Print Assumptions sweep_sound.
Print Assumptions reduce_sound.
Print Assumptions reduce_bounds.
Print Assumptions reduce_fresh.
End NegativeReduce.


(* Normal negative exits of C++ solve's initial unit scan and extend. *)
Require Import Coq.Arith.PeanoNat Coq.Bool.Bool Coq.Lists.List.
Module NegativeExtend.
Module E := ExtendProof.
Definition Clause := (E.Word * E.Word)%type.
Definition Watch := nat -> bool -> list Clause.
Definition Reduce := E.State -> option E.State -> Prop.
Definition blank : E.State := fun _ => None.
Definition K (s:E.State) (i:nat) := match s i with Some _ => true | None => false end.
Definition raw (k v:E.Word) : E.State := fun i => if k i then Some (v i) else None.
Definition On (p:E.Word) := exists i, p i = true.
Definition Only (p:E.Word) (i:nat) := p i = true /\ forall j, p j = true -> j = i.
Definition Many (p:E.Word) := exists i j, p i = true /\ p j = true /\ i <> j.
Definition survives (out:option E.State) (x:E.Word) :=
  match out with Some t => E.Fits t x | None => False end.
Definition watch_ok (w:Watch) (x:E.Word) :=
  forall i b c, In c (w i b) -> E.Holds (fst c) (snd c) x.
Definition reduce_ok (r:Reduce) (x:E.Word) :=
  forall s out, r s out -> E.Fits s x -> survives out x.

(* BEGIN pointwise C++ expressions *)
Definition conflict (s d:E.State) : E.Word := fun i => andb (andb (xorb (E.Stored s i) (E.Stored d i)) (K d i)) (K s i).
Definition pending (s d:E.State) : E.Word := fun i => andb (K d i) (negb (K s i)).
Definition mergedK (s d:E.State) : E.Word := fun i => orb (K s i) (K d i).
Definition mergedV (s d:E.State) : E.Word := fun i => orb (E.Stored s i) (andb (E.Stored d i) (K d i)).
Definition hit (s:E.State) (c:Clause) : E.Word := fun i => andb (andb (xorb (E.Stored s i) (snd c i)) (fst c i)) (K s i).
Definition rem (s:E.State) (c:Clause) : E.Word := fun i => andb (fst c i) (negb (K s i)).
Definition forcedK (s:E.State) (m:E.Word) : E.Word := fun i => orb (K s i) (m i).
Definition forcedV (s:E.State) (c:Clause) (m:E.Word) : E.Word := fun i => orb (E.Stored s i) (andb (m i) (negb (snd c i))).
Definition queued (p m:E.Word) : E.Word := fun i => orb (p i) (m i).
Definition taken (s:E.State) (c:Clause) : E.Word := fun i => andb (K s i) (fst c i).
Definition met (s:E.State) (c:Clause) : E.Word := fun i => andb (andb (xorb (E.Stored s i) (snd c i)) (K s i)) (fst c i).
(* END pointwise C++ expressions *)

Definition merge s d := raw (mergedK s d) (mergedV s d).
Definition force s c := raw (forcedK s (rem s c)) (forcedV s c (rem s c)).
Definition unitWrite s c := raw (forcedK s (fst c)) (forcedV s c (fst c)).
Definition remove (p:E.Word) (i:nat) : E.Word := fun j => if Nat.eq_dec i j then false else p j.

Lemma conflict_dead : forall s d x, E.Fits s x -> E.Fits d x -> On (conflict s d) -> False.
Proof.
  intros s d x a b [i h]. unfold conflict,E.Stored,K in h.
  destruct (s i) as [u|] eqn:S, (d i) as [v|] eqn:D.
  - rewrite <- (a i u S), <- (b i v D) in h. destruct (x i); discriminate.
  - destruct u; discriminate.
  - destruct v; discriminate.
  - discriminate.
Qed.

Lemma merge_exact : forall s d, ~On (conflict s d) ->
 forall x, E.Fits (merge s d) x <-> E.Fits s x /\ E.Fits d x.
Proof.
  intros s d ok x.
  assert (eq : forall i, merge s d i = E.Merge s d i).
  { intro i. unfold merge,raw,mergedK,mergedV,K,E.Stored,E.Merge.
    destruct (s i) as [u|] eqn:S, (d i) as [v|] eqn:D.
    - destruct u,v; try reflexivity; exfalso; apply ok; exists i;
        unfold conflict,K,E.Stored; rewrite S,D; reflexivity.
    - destruct u; reflexivity.
    - destruct v; reflexivity.
    - reflexivity. }
  assert (compat:E.Compatible s d).
  { intros i u v S D. destruct u,v; try reflexivity; exfalso; apply ok;
      exists i; unfold conflict,K,E.Stored; rewrite S,D; reflexivity. }
  rewrite <- (E.fits_merge s d x compat).
  split; intros h i b e; apply (h i b); [rewrite eq | rewrite <- eq]; exact e.
Qed.

Lemma rem_true : forall s c x, E.Holds (fst c) (snd c) x ->
  E.Fits s x -> ~ On (hit s c) -> exists i, rem s c i = true /\ x i <> snd c i.
Proof.
  intros s c x [i [a b]] f nh. exists i. split.
  - unfold rem,K. rewrite a. destruct (s i) as [u|] eqn:S.
    + exfalso. apply nh. exists i. unfold hit,K,E.Stored. rewrite S,a.
      rewrite (f i u S) in b. destruct u,(snd c i); try reflexivity; contradiction.
    + reflexivity.
  - exact b.
Qed.

Lemma force_keeps : forall s c x, E.Holds (fst c) (snd c) x ->
  E.Fits s x -> ~ On (hit s c) -> forall j, Only (rem s c) j -> E.Fits (force s c) x.
Proof.
  intros s c x h f nh j [r one] i b t.
  destruct (rem_true s c x h f nh) as [k [rk diff]].
  unfold force,raw,forcedK,forcedV in t.
  destruct (rem s c i) eqn:R.
  - assert (e:i=k) by (rewrite (one i R),(one k rk);reflexivity).
    subst k. unfold rem,K in R. unfold K,E.Stored in t.
    destruct (s i) as [u|] eqn:S.
    + destruct (fst c i); discriminate.
    + simpl in t. injection t as eq. rewrite <- eq.
      destruct (x i),(snd c i); try reflexivity; contradiction.
  - unfold K,E.Stored in t. destruct (s i) as [u|] eqn:S.
    + destruct u; simpl in t; injection t as eq; subst b; exact (f i _ S).
    + discriminate.
Qed.

Lemma force_back : forall s c y, E.Fits (force s c) y -> E.Fits s y.
Proof.
  intros s c y f i b S. apply (f i b).
  unfold force,raw,forcedK,forcedV,rem,E.Stored,K. rewrite S.
  destruct b,(fst c i); reflexivity.
Qed.
(* A watch scan is ordered. A pending bit may be removed in any order. *)
Definition Flow := (E.State * E.Word)%type.
Inductive scan : list Clause -> E.State -> E.Word -> option Flow -> Prop :=
| EndScan : forall s p, scan nil s p (Some (s,p))
| HitSkip : forall c cs s p z, On (hit s c) -> scan cs s p z -> scan (c::cs) s p z
| MissDead : forall c cs s p, ~ On (hit s c) -> ~ On (rem s c) -> scan (c::cs) s p None
| MissSingle : forall c cs s p z j, ~ On (hit s c) -> Only (rem s c) j ->
    scan cs (force s c) (queued p (rem s c)) z -> scan (c::cs) s p z
| MissMany : forall c cs s p z, ~ On (hit s c) -> Many (rem s c) ->
    scan cs s p z -> scan (c::cs) s p z.

Inductive drain (w:Watch) : E.State -> E.Word -> option E.State -> Prop :=
| EndDrain : forall s p, ~ On p -> drain w s p (Some s)
| DeadDrain : forall s (p:E.Word) i, p i = true ->
    scan (w i (E.Stored s i)) s (remove p i) None -> drain w s p None
| NextDrain : forall s (p:E.Word) i t q out, p i = true ->
    scan (w i (E.Stored s i)) s (remove p i) (Some (t,q)) ->
    drain w t q out -> drain w s p out.

Inductive run (w:Watch) (r:Reduce) : E.State -> E.State -> option E.State -> Prop :=
| Clash : forall s d, On (conflict s d) -> run w r s d None
| WatchDead : forall s d, ~On (conflict s d) ->
    drain w (merge s d) (pending s d) None -> run w r s d None
| NoEqs : forall s d t, ~On (conflict s d) ->
    drain w (merge s d) (pending s d) (Some t) -> run w r s d (Some t)
| AlgebraDead : forall s d t, ~On (conflict s d) ->
    drain w (merge s d) (pending s d) (Some t) -> r t None -> run w r s d None
| NoUnits : forall s d t fixed, ~On (conflict s d) ->
    drain w (merge s d) (pending s d) (Some t) -> r t (Some fixed) ->
    ~ On (K fixed) -> run w r s d (Some t)
| Restart : forall s d t fixed out, ~On (conflict s d) ->
    drain w (merge s d) (pending s d) (Some t) -> r t (Some fixed) ->
    On (K fixed) -> run w r t fixed out -> run w r s d out.

Definition rows_ok (cs:list Clause) (x:E.Word) :=
  forall c, In c cs -> E.Holds (fst c) (snd c) x.
Lemma scan_keeps : forall cs s p z, scan cs s p z ->
  forall x, rows_ok cs x -> E.Fits s x ->
  match z with Some f => E.Fits (fst f) x | None => False end.
Proof.
  intros cs s p z h. induction h as [s p|c cs s p z hit0 sc ih|c cs s p nh nr|
    c cs s p z j nh singleton sc ih|c cs s p z nh many sc ih]; intros x all fits.
  - exact fits.
  - exact (ih x (fun a h => all a (or_intror h)) fits).
  - destruct (rem_true s c x (all c (or_introl eq_refl)) fits nh) as [i [t _]].
    exact (nr (ex_intro _ i t)).
  - apply (ih x (fun a h => all a (or_intror h))).
    exact (force_keeps s c x (all c (or_introl eq_refl)) fits nh j singleton).
  - exact (ih x (fun a h => all a (or_intror h)) fits).
Qed.

Lemma drain_keeps : forall w s p out, drain w s p out ->
  forall x, watch_ok w x -> E.Fits s x -> survives out x.
Proof.
  intros w s p out h. induction h as [s p off|s p i pick dead|s p i t q z pick sc dr ih];
    intros x good fits.
  - exact fits.
  - exact (scan_keeps _ _ _ _ dead x (good i _) fits).
  - apply (ih x good). exact (scan_keeps _ _ _ _ sc x (good i _) fits).
Qed.

Theorem extend_keeps : forall w r s d out, run w r s d out ->
  forall x, watch_ok w x -> reduce_ok r x -> E.Fits s x -> E.Fits d x -> survives out x.
Proof.
  intros w r s d out h. induction h as [s d clash|s d ok dr|s d t ok dr|
    s d t ok dr red|s d t fixed ok dr red no|s d t fixed z ok dr red more rest ih];
    intros x watch redok fs fd.
  all: try exact (conflict_dead s d x fs fd clash).
  all: pose proof (drain_keeps _ _ _ _ dr x watch (proj2 (merge_exact s d ok x) (conj fs fd))) as a.
  - exact a.
  - exact a.
  - exact (redok t None red a).
  - exact a.
  - exact (ih x watch redok a (redok _ _ red a)).
Qed.

(* Successful outer rounds cannot forget commitments, even for words that
   do not satisfy the original formula. *)
Lemma scan_back : forall cs s p z, scan cs s p z ->
  forall y, (match z with Some f => E.Fits (fst f) y | None => False end) -> E.Fits s y.
Proof.
  intros cs s p z h. induction h as [s p|c cs s p z hit0 sc ih|c cs s p nh nr|
    c cs s p z j nh singleton sc ih|c cs s p z nh many sc ih]; intros y h.
  - exact h.
  - exact (ih y h).
  - destruct h.
  - exact (force_back s c y (ih y h)).
  - exact (ih y h).
Qed.

Lemma drain_back : forall w s p out, drain w s p out ->
  forall y, survives out y -> E.Fits s y.
Proof.
  intros w s p out h. induction h as [s p off|s p i pick dead|s p i t q z pick sc dr ih];
    intros y h.
  - exact h.
  - destruct h.
  - exact (scan_back _ _ _ _ sc y (ih y h)).
Qed.

Lemma run_back : forall w r s d out, run w r s d out ->
  forall y, survives out y -> E.Fits s y /\ E.Fits d y.
Proof.
  intros w r s d out h. induction h as [s d clash|s d ok dr|s d t ok dr|
    s d t ok dr red|s d t fixed ok dr red no|s d t fixed z ok dr red more rest ih];
    intros y h.
  - destruct h.
  - destruct h.
  - exact (proj1 (merge_exact _ _ ok y) (drain_back _ _ _ _ dr y h)).
  - destruct h.
  - exact (proj1 (merge_exact _ _ ok y) (drain_back _ _ _ _ dr y h)).
  - exact (proj1 (merge_exact _ _ ok y) (drain_back _ _ _ _ dr y (proj1 (ih y h)))).
Qed.

Theorem extend_back : forall w r s d t, run w r s d (Some t) ->
  forall y, E.Fits t y -> E.Fits s y /\ E.Fits d y.
Proof. intros w r s d t h. exact (run_back _ _ _ _ _ h). Qed.

Lemma bits_of : forall s t, (forall y, E.Fits t y -> E.Fits s y) ->
  forall i v, s i = Some v -> t i = Some v.
Proof.
  intros s t sub i v old.
  pose (y := fun j => match t j with Some b => b | None => negb v end).
  assert (fits : E.Fits t y).
  { intros j b h. unfold y. rewrite h. reflexivity. }
  pose proof (sub y fits i v old) as e. unfold y in e.
  destruct (t i) as [u|].
  - rewrite e. reflexivity.
  - destruct v; discriminate.
Qed.

Theorem extend_sub : forall w r s d t, run w r s d (Some t) ->
  (forall i v, s i = Some v -> t i = Some v) /\ (forall i v, d i = Some v -> t i = Some v).
Proof.
  intros w r s d t h. split.
  - exact (bits_of s t (fun y f => proj1 (extend_back w r s d t h y f))).
  - exact (bits_of d t (fun y f => proj2 (extend_back w r s d t h y f))).
Qed.

(* solve() processes unit clauses before its first extension. *)
Inductive units : list Clause -> E.State -> option E.State -> Prop :=
| UnitsDone : forall s, units nil s (Some s)
| UnitsZero : forall c cs s, ~ On (fst c) -> units (c::cs) s None
| UnitsMany : forall c cs s out, Many (fst c) -> units cs s out -> units (c::cs) s out
| UnitsMet : forall c cs s out i, Only (fst c) i -> On (met s c) ->
    units cs s out -> units (c::cs) s out
| UnitsDead : forall c cs s i, Only (fst c) i -> ~ On (met s c) ->
    On (taken s c) -> units (c::cs) s None
| UnitsWrite : forall c cs s out i, Only (fst c) i -> ~ On (met s c) ->
    ~ On (taken s c) -> units cs (unitWrite s c) out -> units (c::cs) s out.

Lemma only_neq : forall (c:Clause) x i, Only (fst c) i -> E.Holds (fst c) (snd c) x ->
  forall j, fst c j = true -> x j <> snd c j.
Proof.
  intros c x i [_ only] [k [m h]] j a. rewrite (only j a). rewrite (only k m) in h. exact h.
Qed.

Lemma units_keep_from : forall cs s out, units cs s out ->
  forall x, rows_ok cs x -> E.Fits s x -> survives out x.
Proof.
  intros cs s out h. induction h as [s|c cs s zero|c cs s z many rest ih|
    c cs s z i one sat rest ih|c cs s i one nh clash|c cs s z i one nh fresh rest ih];
    intros x good fits.
  - exact fits.
  - destruct (good c (or_introl eq_refl)) as [i [m _]].
    exact (zero (ex_intro _ i m)).
  - exact (ih x (fun a h => good a (or_intror h)) fits).
  - exact (ih x (fun a h => good a (or_intror h)) fits).
  - destruct clash as [j a]. unfold taken,K in a.
    destruct (s j) as [u|] eqn:J.
    + simpl in a.
      pose proof (only_neq _ _ _ one (good c (or_introl eq_refl)) j a) as diff.
      rewrite (fits j u J) in diff. apply nh. exists j.
      unfold met,K,E.Stored. rewrite J,a. destruct u,(snd c j); try reflexivity; contradiction.
    + discriminate.
  - apply (ih x (fun a h => good a (or_intror h))).
    intros j b a. unfold unitWrite,raw,forcedK,forcedV,K,E.Stored in a.
    destruct (s j) as [u|] eqn:J, (fst c j) eqn:M.
    + exfalso. apply fresh. exists j. unfold taken,K. rewrite J,M. reflexivity.
    + destruct u; simpl in a; injection a as eq; subst b; exact (fits j _ J).
    + pose proof (only_neq _ _ _ one (good c (or_introl eq_refl)) j M) as diff.
      simpl in a. injection a as eq. rewrite <- eq.
      destruct (x j),(snd c j); try reflexivity; contradiction.
    + discriminate.
Qed.

Theorem units_keep : forall cs out, units cs blank out ->
 forall x, (forall c, In c cs -> E.Holds (fst c) (snd c) x) -> survives out x.
Proof.
  intros cs out u x good. apply (units_keep_from _ _ _ u x good).
  intros i b h. discriminate.
Qed.

(* Bucket membership is the only watch invariant needed for no false
   negatives. Missing entries or duplicate visits cannot cause a conflict. *)
Definition push (w:Watch) (i:nat) (b:bool) (c:Clause) : Watch :=
  fun j d => if andb (Nat.eqb i j) (Bool.eqb b d)
             then w j d ++ (c::nil) else w j d.

Inductive watched (cs:list Clause) : Watch -> Prop :=
| EmptyWatch : watched cs (fun _ _ => nil)
| PushWatch : forall w i b c, watched cs w -> In c cs -> watched cs (push w i b c).

Theorem watch_from_rows : forall cs w, watched cs w -> forall x, rows_ok cs x -> watch_ok w x.
Proof.
  intros cs w h. induction h as [|w i b c h ih mem]; intros x good j d row has.
  - destruct has.
  - unfold push in has. destruct (andb (Nat.eqb i j) (Bool.eqb b d)).
    + apply in_app_iff in has. destruct has as [old|[eq|no]].
      * exact (ih x good j d row old).
      * subst row. exact (good c mem).
      * destruct no.
    + exact (ih x good j d row has).
Qed.

(* values in a C++ request may include bits outside assign. Projecting
   the request to an option-valued function loses no relevant bit. *)
Lemma request_projection : forall s assign values i,
  conflict s (raw assign values) i =
    andb (andb (xorb (E.Stored s i) (values i)) (assign i)) (K s i) /\
  pending s (raw assign values) i = andb (assign i) (negb (K s i)) /\
  mergedK s (raw assign values) i = orb (K s i) (assign i) /\
  mergedV s (raw assign values) i = orb (E.Stored s i) (andb (values i) (assign i)).
Proof.
  intros s a v i. unfold conflict,pending,mergedK,mergedV,E.Stored,K,raw.
  destruct (s i) as [b|],(a i),(v i); try destruct b; repeat split; reflexivity.
Qed.

Lemma canonical_writes : forall s d c m i,
  (mergedK s d i = false -> mergedV s d i = false) /\
  (forcedK s m i = false -> forcedV s c m i = false).
Proof.
  intros s d c m i. split.
  - unfold mergedK,mergedV,K,E.Stored.
    destruct (s i),(d i); intros h; try discriminate; reflexivity.
  - unfold forcedK,forcedV,K,E.Stored.
    destruct (s i),(m i); intros h; try discriminate; reflexivity.
Qed.
Print Assumptions merge_exact.
Print Assumptions scan_keeps.
Print Assumptions drain_keeps.
Print Assumptions extend_keeps.
Print Assumptions extend_back.
Print Assumptions extend_sub.
Print Assumptions units_keep.
Print Assumptions watch_from_rows.
Print Assumptions request_projection.
Print Assumptions canonical_writes.
End NegativeExtend.

(* Semantic projection of finite repair traces. Every positive branch of the
   pinned bodies has a constructor. Failed speculation carries no authority.
   State is passed by value except for the final assignment in try_repair. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module NegativeRepair.
Module E := ExtendProof.
Module W := WitnessRef.
Definition sub (s a:E.State) := forall i v, s i = Some v -> a i = Some v.
Lemma sub_refl : forall s, sub s s.
Proof. intros s i v h. exact h. Qed.
Lemma trans : forall s a b, sub s a -> sub a b -> sub s b.
Proof. intros s a b h j i v e. exact (j i v (h i v e)). Qed.
Definition pick (i:nat) (v:bool) : E.State :=
  fun j => if Nat.eqb j i then Some v else None.
Lemma picked : forall i v, pick i v i = Some v.
Proof. intros. unfold pick. rewrite Nat.eqb_refl. reflexivity. Qed.
Lemma pick_fit : forall i v (x:E.Word), x i = v -> E.Fits (pick i v) x.
Proof.
  intros i v x h j b. unfold pick. destruct (Nat.eqb j i) eqn:eq.
  - apply Nat.eqb_eq in eq. subst j. intros k. injection k. intro e.
    rewrite h. exact e.
  - discriminate.
Qed.
Definition mask (s:E.State) : E.Word :=
  fun i => match s i with None => false | Some _ => true end.
Definition change (m v:E.Word) (flip:bool) (x:E.Word) : E.Word :=
  fun i => if m i then (if flip then negb (x i) else v i) else x i.
Definition check (c:W.Packed) (m:E.Word) (flip:bool) : E.State :=
  fun i => if fst c i then
             if flip then Some (xorb (snd c i) (m i))
             else if m i then None else Some (snd c i)
           else None.
Definition one (t:nat) : E.Word := fun i => Nat.eqb i t.
Definition plus (k:E.Word) (g:nat) : E.Word := fun i => orb (k i) (Nat.eqb i g).
Inductive Kind := Single | Block | Toggle.
Definition scope (s d:E.State) (k:E.Word) (t:nat) (kind:Kind) : E.Word :=
  match kind with
  | Single => one t
  | Block => fun i => andb (mask d i) (negb (k i))
  | Toggle => fun i => andb (xorb (E.Stored s i) (E.Stored d i)) (negb (k i))
  end.
Definition write (d:E.State) (kind:Kind) : E.Word :=
  match kind with Toggle => fun _ => false | _ => E.Stored d end.
Definition swaps (kind:Kind) := match kind with Toggle => true | _ => false end.
Section Run.
Variable n : nat.
Variable cs : list W.Packed.
Variable ext : E.State -> E.State -> option E.State -> Prop.
Variable base : E.State.
Hypothesis within : forall c, In c cs -> forall i, fst c i = true -> i < n.
Hypothesis matching : forall s q r, ext s q r -> sub base s ->
  forall x, W.core n cs x -> E.Fits s x -> E.Fits q x ->
            match r with None => False | Some a => E.Fits a x end.
Hypothesis fixed : forall s q a, ext s q (Some a) -> sub s a /\ sub q a.

(* False returns from refute never eliminate an assignment. For true, either
   propagation failed or both recursive calls succeeded on the same bit. *)
Inductive Refute : E.State -> E.State -> Prop :=
| Miss : forall s q, ext s q None -> Refute s q
| Both : forall s q a i, ext s q (Some a) ->
    Refute a (pick i false) -> Refute a (pick i true) -> Refute s q.

Lemma refute_excludes : forall s q, Refute s q -> sub base s ->
   forall x, W.core n cs x -> E.Fits s x -> E.Fits q x -> False.
Proof.
  intros s q trace. induction trace as [s q h|s q a i h l il r ir];
    intros roots x model fit req.
  - exact (matching s q None h roots x model fit req).
  - pose proof (matching s q (Some a) h roots x model fit req) as have.
    pose proof (trans _ _ _ roots (proj1 (fixed _ _ _ h))) as roots'.
    destruct (x i) eqn:v.
    + exact (ir roots' x model have (pick_fit i true x v)).
    + exact (il roots' x model have (pick_fit i false x v)).
Qed.

(* Exactly the three continue conditions or a successful refute. *)
Inductive Passed (s:E.State) (m v:E.Word) (flip:bool) (c:W.Packed) : Prop :=
| Untouched : (forall i, fst c i = true -> m i = false) -> Passed s m v flip c
| SetTrue : flip = false ->
    (exists i, fst c i = true /\ m i = true /\ v i <> snd c i) -> Passed s m v flip c
| Clashes : (exists i a b, s i = Some a /\ check c m flip i = Some b /\ a <> b) ->
    Passed s m v flip c
| Proved : Refute s (check c m flip) -> Passed s m v flip c.
Definition Safe s m v flip := Forall (Passed s m v flip) cs.

Lemma failure_preimage : forall c, In c cs -> forall m v flip x,
    W.test n c (change m v flip x) = false -> E.Fits (check c m flip) x.
Proof.
  intros c member m v flip x failed i b req.
  unfold check in req. destruct (fst c i) eqn:active; [|discriminate].
  assert (hit : change m v flip x i = snd c i).
  { destruct (xorb (change m v flip x i) (snd c i)) eqn:e.
    - exfalso. assert (pass : W.test n c (change m v flip x) = true).
      { unfold W.test. apply existsb_exists. exists i. split.
        - apply in_seq. simpl. split. exact (Nat.le_0_l _). exact (within c member i active).
        - rewrite active,e. reflexivity. }
      rewrite failed in pass. discriminate.
    - destruct (change m v flip x i), (snd c i); simpl in e; try discriminate; reflexivity. }
  unfold change in hit.
  destruct flip, (m i), (x i), (snd c i); simpl in *; try discriminate;
    injection req; intros; subst; reflexivity.
Qed.

Lemma passed_preserves : forall s m v flip c, Passed s m v flip c ->
  In c cs -> sub base s -> forall x, W.core n cs x -> E.Fits s x ->
  W.test n c x = true -> W.test n c (change m v flip x) = true.
Proof.
  intros s m v flip c h member roots x model fit old.
  destruct (W.test n c (change m v flip x)) eqn:e; [reflexivity|].
  exfalso. pose proof (failure_preimage _ member _ _ _ _ e) as req.
  destruct h as [un|off [i [active [on neq]]]|[i [a [b [sa [qb neq]]]]]|r].
  - unfold W.test in old. apply existsb_exists in old. destruct old as [i [inside witness]].
    apply andb_true_iff in witness. destruct witness as [active good].
    assert (eq : x i = snd c i).
    { apply req. unfold check. rewrite active,(un i active). destruct flip, (snd c i); reflexivity. }
    rewrite eq in good. destruct (snd c i); discriminate.
  - subst flip. assert (good : W.test n c (change m v false x) = true).
    { unfold W.test. apply existsb_exists. exists i. split.
      - apply in_seq. simpl. split. exact (Nat.le_0_l _). exact (within _ member _ active).
      - unfold change. rewrite active,on. destruct (v i),(snd c i); try reflexivity;
          exfalso; apply neq; reflexivity. }
    rewrite e in good. discriminate.
  - apply neq. rewrite <- (fit i a sa), <- (req i b qb). reflexivity.
  - exact (refute_excludes _ _ r roots x model fit req).
Qed.

Lemma scan_preserves : forall s m v flip, Safe s m v flip -> sub base s ->
  forall x, W.core n cs x -> E.Fits s x -> W.core n cs (change m v flip x).
Proof.
  intros s m v flip run roots x model fit.
  assert (loop : forall ds, (forall c, In c ds -> In c cs) -> W.core n ds x ->
                            W.core n ds (change m v flip x)).
  { induction ds as [|c ds ih].
    - intros. exact I.
    - intros incl [head tail]. split.
      + assert (mem : In c cs) by (apply incl; left; reflexivity).
        unfold Safe in run. rewrite Forall_forall in run.
        exact (passed_preserves s m v flip c (run c mem) mem roots x model fit head).
      + apply ih. intros q member. apply incl. right. exact member. exact tail. }
  exact (loop cs (fun c m => m) model).
Qed.


Definition keep (k:E.Word) (x y:E.Word) := forall i, k i = true -> y i = x i.
Definition map_of (s d:E.State) (k:E.Word) (t:nat) (kind:Kind) :=
  change (scope s d k t kind) (write d kind) (swaps kind).
Lemma keeps_bits : forall s d k t kind, k t = false ->
  forall x, keep k x (map_of s d k t kind x).
Proof.
  intros s d k t kind free x i on.
  unfold map_of, change, scope, one.
  destruct kind.
  - destruct (Nat.eqb i t) eqn:h; [|reflexivity].
    apply Nat.eqb_eq in h. subst i. rewrite free in on. discriminate.
  - rewrite on. destruct (mask d i); reflexivity.
  - rewrite on. destruct (xorb (E.Stored s i) (E.Stored d i)); reflexivity.
Qed.
Lemma hits_target : forall s d k t kind v x, k t = false ->
  s t = Some (negb v) -> d t = Some v -> E.Fits s x ->
  map_of s d k t kind x t = v.
Proof.
  intros s d k t kind v x free src dst f.
  unfold map_of, change, scope, write, swaps, one, mask, E.Stored.
  destruct kind; rewrite ?Nat.eqb_refl, ?free, ?src, ?dst, ?(f t _ src);
    destruct v; reflexivity.
Qed.

(* The outer scan may try arbitrary fresh guards. Only the first selected
   one reaches the two-value inner loop. The continuation is mandatory
   for every nonfailed source extension, with a separate destination. *)
Inductive Repair : E.State -> E.State -> E.Word -> nat -> Prop :=
| Leaf : forall s d k t kind,
    Safe s (scope s d k t kind) (write d kind) (swaps kind) -> Repair s d k t
| Guard : forall s d k t g (a:bool -> option E.State) (b:bool -> E.State),
    s g = None -> d g = None -> k g = false ->
    (forall j, ext s (pick g j) (a j)) ->
    (forall j u, a j = Some u -> ext d (pick g j) (Some (b j))) ->
    (forall j u, a j = Some u -> Repair u (b j) (plus k g) t) -> Repair s d k t.

Theorem repair_image : forall s d k t, Repair s d k t -> sub base s ->
  k t = false -> forall v, s t = Some (negb v) -> d t = Some v ->
  forall x, W.core n cs x -> E.Fits s x ->
  exists y, W.core n cs y /\ keep k x y /\ y t = v.
Proof.
  intros s d k t r.
  induction r as [s d k t kind leaf|s d k t g a b fresh fd fk src dst child ih];
    intros roots free v h j x model fit.
  - exists (map_of s d k t kind x). split.
    + exact (scan_preserves _ _ _ _ leaf roots x model fit).
    + split. exact (keeps_bits _ _ _ _ _ free x).
      exact (hits_target _ _ _ _ _ _ _ free h j fit).
  - pose proof (src (x g)) as side.
    destruct (a (x g)) as [u|] eqn:out.
    + pose proof (matching _ _ _ side roots x model fit (pick_fit g (x g) x eq_refl)) as alive.
      pose proof (proj1 (fixed _ _ _ side)) as left.
      pose proof (proj1 (fixed _ _ _ (dst _ u out))) as right.
      assert (unused : plus k g t = false).
      { unfold plus. rewrite free. destruct (Nat.eqb t g) eqn:eq.
        - apply Nat.eqb_eq in eq. subst g. rewrite fresh in h. discriminate.
        - reflexivity. }
      destruct (ih _ u out (trans _ _ _ roots left) unused v (left _ _ h)
                 (right _ _ j) x model alive) as [y [m [saved tv]]].
      exists y. split. exact m. split.
      * intros i on. apply saved. unfold plus. rewrite on. reflexivity.
      * exact tv.
    + exfalso. exact (matching _ _ _ side roots x model fit (pick_fit g (x g) x eq_refl)).
Qed.

(* All failing speculative calls are by value, with no caller assignment.
   Commit is the unique final write from a successful try_repair call. *)
Inductive Attempt : E.State -> bool -> E.State -> Prop :=
| NoCommit : forall s, Attempt s false s
| Commit : forall s t v src dst,
   ext s (pick t (negb v)) (Some src) -> ext s (pick t v) (Some dst) ->
   Repair src dst (mask s) t -> Attempt s true dst.
Lemma fresh_from_extensions : forall s t v src dst,
  ext s (pick t (negb v)) (Some src) -> ext s (pick t v) (Some dst) -> s t = None.
Proof.
  intros s t v src dst hs hd.
  destruct (s t) as [b|] eqn:h; [|reflexivity].
  destruct (fixed _ _ _ hs) as [a c].
  destruct (fixed _ _ _ hd) as [e g].
  specialize (a _ _ h). specialize (e _ _ h).
  specialize (c t _ (picked t (negb v))). specialize (g t _ (picked t v)).
  rewrite a in c. rewrite e in g.
  destruct b, v; discriminate.
Qed.
Theorem try_retains : forall s success final, Attempt s success final ->
  forall y, E.Fits final y -> E.Fits s y.
Proof.
  intros s success final a. destruct a as [s|s t v src dst hs hd tree].
  - intros y f. exact f.
  - intros y f i z h. apply f. exact (proj1 (fixed _ _ _ hd) i z h).
Qed.
Theorem try_preserves : forall s success final, Attempt s success final -> sub base s ->
  forall x, W.core n cs x -> E.Fits s x -> exists y, W.core n cs y /\ E.Fits final y.
Proof.
  intros s success final a. destruct a as [s|s t v src dst hs hd tree];
    intros roots x model fit.
  - exists x. split. exact model. exact fit.
  - destruct (Bool.bool_dec (x t) v) as [same|opposite].
    + exists x. split. exact model.
      exact (matching _ _ _ hd roots x model fit (pick_fit t v x same)).
    + pose proof (fresh_from_extensions _ _ _ _ _ hs hd) as free.
      assert (op : x t = negb v).
      { destruct (x t), v; try reflexivity; exfalso; apply opposite; reflexivity. }
      assert (unused : mask s t = false) by (unfold mask; rewrite free; reflexivity).
      destruct (fixed _ _ _ hs) as [prior source].
      pose proof (proj2 (fixed _ _ _ hd)) as dest.
      pose proof (matching _ _ _ hs roots x model fit (pick_fit t _ x op)) as fitsrc.
      destruct (repair_image _ _ _ _ tree (trans _ _ _ roots prior) unused v
                  (source _ _ (picked _ _)) (dest _ _ (picked _ _))
                  x model fitsrc) as [y [my [kept tv]]].
      exists y. split. exact my.
      assert (old : E.Fits s y).
      { intros i z h. rewrite <- (fit i z h). apply kept. unfold mask. rewrite h. reflexivity. }
      exact (matching _ _ _ hd roots y my old (pick_fit _ _ _ tv)).
Qed.
End Run.
Print Assumptions refute_excludes.
Print Assumptions failure_preimage.
Print Assumptions scan_preserves.
Print Assumptions keeps_bits.
Print Assumptions hits_target.
Print Assumptions repair_image.
Print Assumptions fresh_from_extensions.
Print Assumptions try_retains.
Print Assumptions try_preserves.
End NegativeRepair.

(* Finite false-return semantics for the pinned fallback search methods.
   The paired trials are read-only except for diagnostics, capture and fuel.
   Choices of probe, preferred branch and harmless skipped probes are erased. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module NegativeSearch.
Module E := ExtendProof.
Definition DB := list (E.Word * bool).
Definition Blank : E.State := fun _ => None.
Definition ask (t:nat) (b:bool) : E.State :=
  fun i => if Nat.eq_dec i t then Some b else None.
Definition bit (t:nat) : E.Word :=
  fun i => if Nat.eq_dec i t then true else false.
Definition Post (o:option E.State) (x:E.Word) :=
  match o with None => False | Some s => E.Fits s x end.
Definition TrueDB (n:nat) (q:DB) (x:E.Word) :=
  forall a b, In (a,b) q -> E.Dot n a x = b.
Definition frame (s u:E.State) := forall x, E.Fits u x -> E.Fits s x.
Definition Common (a b d:E.State) :=
  forall i v, d i = Some v -> a i = Some v /\ b i = Some v.
(* A learned entry uses the two singleton positions and the polarity of
   the left trial. The masks are distinct, so exclusive sum is union. *)
Definition Origin (n t:nat) (a b:E.State) (m:E.Word) (v:bool) :=
  exists i, t < n /\ i < n /\ i <> t /\ a i = Some v /\
      b i = Some (negb v) /\ m = E.Sum (bit t) (bit i).
Definition Batch (n t:nat) (a b:E.State) (es:DB) :=
  forall m v, In (m,v) es -> Origin n t a b m v.
Lemma dot_bit : forall n i x, i < n -> E.Dot n (bit i) x = x i.
Proof.
  intros n i x less. apply E.dot_singleton. exact less.
  unfold bit. destruct (Nat.eq_dec i i); congruence.
  intros j diff. unfold bit. destruct (Nat.eq_dec j i); congruence.
Qed.
Lemma ask_fits : forall (x:E.Word) t, E.Fits (ask t (x t)) x.
Proof.
  intros x t i v h. unfold ask in h. destruct (Nat.eq_dec i t) as [->|no].
  now inversion h. discriminate.
Qed.
Lemma append_db : forall n q es x, TrueDB n q x -> TrueDB n es x -> TrueDB n (q ++ es) x.
Proof.
  intros n q es x a b m v h. apply in_app_or in h. destruct h as [p|p].
  exact (a m v p). exact (b m v p).
Qed.

Section Engine.
Variable n:nat.
Variable G:E.Word -> Prop.
Variable extend : DB -> E.State -> E.State -> option E.State -> Prop.
Variable stop : E.State -> Prop.
Variable commit : DB -> E.State -> E.State -> Prop.
Definition scoped (q:DB) (s:E.State) :=
  forall x, G x -> E.Fits s x -> TrueDB n q x.
Definition live (s:E.State) := exists x, G x /\ E.Fits s x.
Definition trials q s t l r :=
  extend q s (ask t false) l /\ extend q s (ask t true) r.
Definition survives q (o:option E.State) :=
  match o with None => False | Some a => scoped q a /\ live a end.

Hypothesis extend_preserves :
  forall q s d o, extend q s d o -> forall x, G x -> TrueDB n q x ->
    E.Fits s x -> E.Fits d x -> Post o x.
Hypothesis extend_retains :
  forall q s d u, extend q s d (Some u) -> frame s u.
Hypothesis stop_empty : forall s, stop s -> live s -> False.
Hypothesis commit_ok : forall q s u, commit q s u -> scoped q s -> live s ->
  frame s u /\ live u.

Lemma narrower : forall q s u, scoped q s -> frame s u -> scoped q u.
Proof.
  intros q s u ok f x model fit. exact (ok x model (f x fit)).
Qed.
Lemma trial_choice : forall q s t l r x, scoped q s -> trials q s t l r ->
  G x -> E.Fits s x -> Post (if x t then r else l) x.
Proof.
  intros q s t l r x h [a b] g f.
  pose proof (ask_fits x t) as d. destruct (x t).
  exact (extend_preserves _ _ _ _ b x g (h x g f) f d).
  exact (extend_preserves _ _ _ _ a x g (h x g f) f d).
Qed.
Lemma trials_cover : forall q s t l r, scoped q s -> live s -> trials q s t l r ->
  survives q l \/ survives q r.
Proof.
  intros q s t l r h [x [g f]] tr.
  pose proof (trial_choice q s t l r x h tr g f) as post.
  destruct tr as [a b]. destruct (x t).
  - right. destruct r as [u|]. split.
    exact (narrower _ _ _ h (extend_retains _ _ _ _ b)).
    exists x. exact (conj g post). exact post.
  - left. destruct l as [u|]. split.
    exact (narrower _ _ _ h (extend_retains _ _ _ _ a)).
    exists x. exact (conj g post). exact post.
Qed.
Lemma new_links : forall q s t a b es, scoped q s ->
  trials q s t (Some a) (Some b) -> Batch n t a b es -> scoped (q ++ es) s.
Proof.
  intros q s t a b es h tr batch x g f. apply append_db. exact (h x g f).
  intros m v inside.
  destruct (batch m v inside) as [i [lt1 [lt2 [diff [A [B ->]]]]]].
  rewrite E.dot_sum, (dot_bit n t x lt1), (dot_bit n i x lt2).
  pose proof (trial_choice _ _ _ _ _ x h tr g f) as side.
  destruct (x t).
  - simpl in side. rewrite (side i _ B). destruct v; reflexivity.
  - simpl in side. rewrite (side i _ A). destruct v; reflexivity.
Qed.
Lemma request_preserves : forall q s d out, scoped q s -> live s ->
  (forall x, G x -> E.Fits s x -> E.Fits d x) ->
  extend q s d out -> survives q out.
Proof.
  intros q s d out h [x [g f]] req call.
  pose proof (extend_preserves _ _ _ _ call x g (h x g f) f (req x g f)) as post.
  destruct out as [u|]. split.
  exact (narrower _ _ _ h (extend_retains _ _ _ _ call)).
  exists x. exact (conj g post). exact post.
Qed.

(* The next control transfer from the main loop. A missing state in Again
   records an immediate false return. A split remembers the two cached states
   in the order actually chosen. A negative child carries its outgoing DB. *)
Inductive Exit := Again : option E.State -> Exit | Both : E.State -> E.State -> Exit.
Inductive Iter : bool -> DB -> E.State -> DB -> Exit -> Prop :=
| EndCheck : forall root q s, stop s -> Iter root q s q (Again None)
| FailedLeft : forall root q s t o, trials q s t None o -> Iter root q s q (Again o)
| FailedRight : forall root q s t o, trials q s t o None -> Iter root q s q (Again o)
| Shared : forall root q s t a b d o, trials q s t (Some a) (Some b) ->
    Common a b d -> extend q s d o -> Iter root q s q (Again o)
| Learned : forall q s t a b es o, trials q s t (Some a) (Some b) ->
    Batch n t a b es -> extend (q ++ es) s Blank o ->
    Iter true q s (q ++ es) (Again o)
| Repaired : forall q s u, commit q s u -> Iter true q s q (Again (Some u))
| Divide : forall root q s t a b (pref:bool), trials q s t (Some a) (Some b) ->
    Iter root q s q (Both (if pref then b else a) (if pref then a else b)).
Definition kept (q:DB) (e:Exit) :=
  match e with
  | Again o => survives q o
  | Both a b => survives q (Some a) \/ survives q (Some b)
  end.
Lemma iter_local : forall root q s q' e, Iter root q s q' e -> root=false -> q'=q.
Proof. intros root q s q' e it. destruct it; intros; congruence. Qed.
Lemma iter_preserves : forall root q s q' e, Iter root q s q' e ->
  scoped q s -> live s -> kept q' e.
Proof.
  intros root q s q' e it.
  destruct it as [root q s bad|root q s t o tr|root q s t o tr|
    root q s t a b d o tr common call|q s t a b es o tr batch call|
    q s u act|root q s t a b pref tr]; intros h w.
  - exact (stop_empty _ bad w).
  - destruct (trials_cover _ _ _ _ _ h w tr) as [z|z]. contradiction. exact z.
  - destruct (trials_cover _ _ _ _ _ h w tr) as [z|z]. exact z. contradiction.
  - refine (request_preserves q s d o h w _ call).
    intros x g f i v assigned. destruct (common i v assigned) as [A B].
    pose proof (trial_choice _ _ _ _ _ x h tr g f) as side.
    destruct (x t). exact (side i v B). exact (side i v A).
  - refine (request_preserves _ s Blank o (new_links _ _ _ _ _ _ h tr batch) w _ call).
    intros x g f i v impossible. discriminate.
  - destruct (commit_ok _ _ _ act h w) as [fr new].
    exact (conj (narrower _ _ _ h fr) new).
  - pose proof (trials_cover _ _ _ _ _ h w tr) as split.
    destruct pref. destruct split as [z|z]. right. exact z. left. exact z. exact split.
Qed.

Inductive Reject : bool -> DB -> E.State -> DB -> Prop :=
| Immediate : forall r q s q', Iter r q s q' (Again None) -> Reject r q s q'
| Restart : forall r q s q1 u q2, Iter r q s q1 (Again (Some u)) ->
    Reject r q1 u q2 -> Reject r q s q2
| Children : forall r q s q1 a b q2 q3, Iter r q s q1 (Both a b) ->
    Reject false q1 a q2 -> Reject false q2 b q3 -> Reject r q s q3.
Theorem sibling_isolation : forall r q s q', Reject r q s q' -> r=false -> q'=q.
Proof.
  intros r q s q' proof.
  induction proof as [r q s q' it|r q s q1 u q2 it rec ih|
                      r q s q1 a b q2 q3 it left ix right iy]; intro nr.
  - exact (iter_local _ _ _ _ _ it nr).
  - rewrite (ih nr). exact (iter_local _ _ _ _ _ it nr).
  - rewrite (iy eq_refl), (ix eq_refl). exact (iter_local _ _ _ _ _ it nr).
Qed.
Theorem reject_empty : forall r q s q', Reject r q s q' -> scoped q s -> live s -> False.
Proof.
  intros r q s q' proof.
  induction proof as [r q s q' it|r q s q1 u q2 it rec ih|
                      r q s q1 a b q2 q3 it left ix right iy]; intros h w.
  - exact (iter_preserves _ _ _ _ _ it h w).
  - destruct (iter_preserves _ _ _ _ _ it h w) as [ok liveu]. exact (ih ok liveu).
  - destruct (iter_preserves _ _ _ _ _ it h w) as [[ok aLive]|[ok bLive]].
    exact (ix ok aLive).
    pose proof (sibling_isolation _ _ _ _ left eq_refl) as same.
    subst q2. exact (iy ok bLive).
Qed.
End Engine.
Print Assumptions trial_choice.
Print Assumptions trials_cover.
Print Assumptions new_links.
Print Assumptions iter_preserves.
Print Assumptions sibling_isolation.
Print Assumptions reject_empty.
End NegativeSearch.

(* A conditional source-refinement theorem for finite negative executions.
   The trace premise describes the operations, including failed calls.
   No oracle for the truth of UNSAT or for repair feasibility is a premise. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module FallbackUnsat.
Module E := ExtendProof.
Module W := WitnessRef.
Module F := NativeRewrite.
Module A := NegativeApi.
Module R := NegativeRank.
Module I := NegativeInitial.
Module D := NegativeReduce.
Module X := NegativeExtend.
Module P := NegativeRepair.
Module S := NegativeSearch.
Definition Rows := list W.Packed.
Definition Within (n:nat) (cs:Rows) :=
  forall c, In c cs -> forall i, fst c i = true -> i<n.
Lemma logical_rows : forall n cs x, W.core n cs x -> R.Models cs x.
Proof.
  intros n cs x. induction cs as [|c cs ih].
  - intros _ d empty. contradiction.
  - intros [hit tail] d [e|mem].
    + subst d. unfold W.test in hit. apply existsb_exists in hit.
      destruct hit as [i [inside ok]]. apply andb_true_iff in ok.
      destruct ok as [yes diff]. exists i. split. exact yes.
      assert (neq : forall a b:bool, xorb a b = true -> a <> b).
      { intros a b ab eab. subst b. destruct a; discriminate ab. }
      exact (neq _ _ diff).
    + exact (ih tail d mem).
Qed.
Lemma prefix : forall n cs extra x, W.core n (cs++extra) x -> W.core n cs x.
Proof.
  intros n cs extra x both. apply (proj1 (W.scan_correct n cs x)).
  apply (W.scan_prefix n cs extra x). apply (proj2 (W.scan_correct n _ x)).
  exact both.
Qed.
Lemma extract_back : forall n cs ds q, I.Extract n cs ds q ->
  forall x, W.core n ds x -> W.core n cs x.
Proof.
  intros n cs ds q h.
  induction h as [|ds es m bad r run ih par|ds es i j z seen b run ih within gather table].
  - intros x g. exact g.
  - intros x g. exact (ih x (prefix _ _ _ _ g)).
  - exact ih.
Qed.
Lemma extract_scope : forall n cs ds q, I.Extract n cs ds q ->
  forall x, W.core n ds x -> S.TrueDB n q x.
Proof.
  intros n cs ds q h x g.
  exact (proj2 (I.extract_sound _ _ _ _ h x (extract_back _ _ _ _ h x g))).
Qed.

(* A call may read any watch table constructed by registrations of current
   clauses. Replacing the table between calls only enlarges this relation. *)
Definition algebra n q : X.Reduce := fun s => D.Run n s q.
Definition call (n:nat) (cs:Rows) (q:S.DB) (s d:E.State) (o:option E.State) :=
  exists watch, X.watched cs watch /\ X.run watch (algebra n q) s d o.
Lemma call_preserves : forall n cs q s d o, call n cs q s d o ->
  forall x, W.core n cs x -> S.TrueDB n q x ->
  E.Fits s x -> E.Fits d x -> S.Post o x.
Proof.
  intros n cs q s d o [watch [reg tr]] x g eq prior req.
  assert (ok : X.reduce_ok (algebra n q) x).
  { intros a z r f. exact (D.reduce_sound n a q z r x f eq). }
  exact (X.extend_keeps _ _ _ _ _ tr x
    (X.watch_from_rows _ _ reg x (logical_rows _ _ _ g)) ok prior req).
Qed.
Lemma call_fixed : forall n cs q s d u, call n cs q s d (Some u) ->
  P.sub s u /\ P.sub d u.
Proof.
  intros n cs q s d u [watch [reg tr]]. exact (X.extend_sub _ _ _ _ _ tr).
Qed.
Lemma back : forall s u, P.sub s u -> S.frame s u.
Proof. intros s u sub x fit i b h. exact (fit i b (sub i b h)). Qed.
Lemma call_frame : forall n cs q s d u, call n cs q s d (Some u) -> S.frame s u.
Proof. intros n cs q s d u h. exact (back s u (proj1 (call_fixed _ _ _ _ _ _ h))). Qed.

Definition end_check cs s :=
  ~ R.Models cs (E.Stored s) /\
  ((exists u, R.Registered cs u /\ (forall i, u i -> exists b, s i = Some b))
      \/ R.Rank cs s []).
Lemma no_end : forall n cs s, end_check cs s -> S.live (W.core n cs) s -> False.
Proof.
  intros n cs s [fail case] [x [g f]].
  refine (R.rejection cs s fail _ x (logical_rows n cs x g) f).
  destruct case as [[u [reg complete]]|empty].
  - left. exact (R.used_closed cs u s reg complete).
  - right. exact empty.
Qed.
Definition repaired n cs q s u := P.Attempt cs (call n cs q) s true u.
Lemma commitment : forall n cs, Within n cs -> forall q s u, repaired n cs q s u ->
  S.scoped n (W.core n cs) q s -> S.live (W.core n cs) s ->
  S.frame s u /\ S.live (W.core n cs) u.
Proof.
  intros n cs within q s u attempt scope [x [g f]].
  assert (matching : forall a d o, call n cs q a d o -> P.sub s a ->
     forall y, W.core n cs y -> E.Fits a y -> E.Fits d y -> S.Post o y).
  { intros a d o run sub y good fit req.
    exact (call_preserves _ _ _ _ _ _ run y good
      (scope y good (back _ _ sub y fit)) fit req). }
  split.
  - exact (P.try_retains cs (call n cs q) (call_fixed n cs q) s true u attempt).
  - exact (P.try_preserves n cs (call n cs q) s within matching (call_fixed n cs q)
      s true u attempt (P.sub_refl s) x g f).
Qed.
Definition Search n cs := S.Reject n (call n cs) (end_check cs) (repaired n cs).
Theorem search_excludes : forall n cs, Within n cs ->
  forall root q s last, Search n cs root q s last ->
  S.scoped n (W.core n cs) q s -> S.live (W.core n cs) s -> False.
Proof.
  intros n cs within.
  exact (S.reject_empty n (W.core n cs) (call n cs) (end_check cs) (repaired n cs)
     (call_preserves n cs) (call_frame n cs) (no_end n cs) (commitment n cs within)).
Qed.

(* Native's matched variant runs a pair pass only with an empty database.
   The effect of each failed test follows from an actual call trace. *)
Definition probe n cs s i u o := call n cs [] s (S.ask i u) o.
Lemma probe_trial : forall n cs s i u o, probe n cs s i u o -> I.Trial n cs s i u o.
Proof.
  intros n cs s i u o h x g f val.
  assert (empty : S.TrueDB n [] x). { intros m b k. contradiction. }
  subst u. exact (call_preserves _ _ _ _ _ _ h x g empty f (S.ask_fits x i)).
Qed.
Inductive DeadSide (n:nat) (cs:Rows) (s:E.State) (i:nat) (u:bool) : Prop :=
| Alone : probe n cs s i u None -> DeadSide n cs s i u
| TwoWays : forall a j, probe n cs s i u (Some a) ->
    probe n cs a j false None -> probe n cs a j true None -> DeadSide n cs s i u.
Lemma side_failed : forall n cs s i u, DeadSide n cs s i u -> I.Impossible n cs s i u.
Proof.
  intros n cs s i u h. destruct h as [one|a j first left right].
  - exact (I.Direct n cs s i u (probe_trial _ _ _ _ _ _ one)).
  - exact (I.Both n cs s i u a j (probe_trial _ _ _ _ _ _ first)
          (probe_trial _ _ _ _ _ _ left) (probe_trial _ _ _ _ _ _ right)).
Qed.
(* Initial probe states can be reused after adding new consequences.
   A watch log for an earlier prefix remains a log of current rows. *)
Inductive Matched (n:nat) : Rows -> E.State -> option (Rows * E.State) -> Prop :=
| Pass : forall cs s, Matched n cs s (Some (cs,s))
| Insert : forall cs s i u a j zero m bad out,
   probe n cs s i u (Some a) -> probe n cs a j zero None ->
   I.Two n i j u zero m bad ->
   Matched n (cs++[(m,bad)]) s out -> Matched n cs s out
| SetOther : forall cs s i u t out, DeadSide n cs s i u ->
   probe n cs s i (negb u) (Some t) -> Matched n cs t out -> Matched n cs s out
| PairDead : forall cs s i u, DeadSide n cs s i u ->
   probe n cs s i (negb u) None -> Matched n cs s None.
Lemma matched_trace : forall n cs s out, Matched n cs s out -> I.PairPass n cs s out.
Proof.
  intros n cs s out h. induction h as [cs s|cs s i u a j zero m bad out ok no two tr ih|
     cs s i u t out dead other tr ih|cs s i u dead other].
  - constructor.
  - exact (I.AddProbe n cs s i u a j zero m bad out
            (probe_trial _ _ _ _ _ _ ok) (probe_trial _ _ _ _ _ _ no) two ih).
  - exact (I.ForceOther n cs s i u t out (side_failed _ _ _ _ _ dead)
            (probe_trial _ _ _ _ _ _ other) ih).
  - exact (I.BothDead n cs s i u (side_failed _ _ _ _ _ dead)
            (probe_trial _ _ _ _ _ _ other)).
Qed.

Inductive AfterInit (n:nat) (cs:Rows) (q:S.DB) (s:E.State) : Prop :=
| Ordinary : forall last, Within n cs -> Search n cs true q s last -> AfterInit n cs q s
| MatchedDead : q=[] -> Matched n cs s None -> AfterInit n cs q s
| MatchedSearch : forall ds t last, q=[] -> Matched n cs s (Some (ds,t)) ->
  Within n ds -> Search n ds true [] t last -> AfterInit n cs q s.
Lemma after_excludes : forall n cs q s, AfterInit n cs q s ->
  (forall x, W.core n cs x -> S.TrueDB n q x) ->
  forall x, W.core n cs x -> E.Fits s x -> False.
Proof.
  intros n cs q s tr all x good fits.
  destruct tr as [last bounded search|emp bad|ds t last emp pp bounded search].
  - refine (search_excludes _ _ bounded _ _ _ _ search _ _).
    + intros y g _. exact (all y g).
    + exists x. exact (conj good fits).
  - exact (I.pairpass _ _ _ _ (matched_trace _ _ _ _ bad) x good fits).
  - destruct (I.pairpass _ _ _ _ (matched_trace _ _ _ _ pp) x good fits)
      as [ok matcht].
    refine (search_excludes _ _ bounded _ _ _ _ search _ _).
    + intros y g f a b mem. contradiction.
    + exists x. exact (conj ok matcht).
Qed.
(* An early successful elimination candidate cannot be a false return.
   If reduction continues, solve discards its temporary forced assignment. *)
Inductive SolveFalse (n:nat) (raw:Rows) : Prop :=
| UnitDead : forall cs q, I.Extract n raw cs q -> X.units cs X.blank None -> SolveFalse n raw
| ReductionDead : forall cs q u, I.Extract n raw cs q -> X.units cs X.blank (Some u) ->
  D.Run n u q None -> SolveFalse n raw
| InitialDead : forall cs q u, I.Extract n raw cs q -> X.units cs X.blank (Some u) ->
  call n cs q X.blank u None -> SolveFalse n raw
| Later : forall cs q u s, I.Extract n raw cs q -> X.units cs X.blank (Some u) ->
  call n cs q X.blank u (Some s) -> AfterInit n cs q s -> SolveFalse n raw.
Theorem solve_excludes : forall n raw, SolveFalse n raw -> forall x, W.core n raw x -> False.
Proof.
  intros n raw run x g.
  assert (blank : E.Fits X.blank x). { intros i b h. change (None = Some b) in h. discriminate h. }
  destruct run as [cs q extr us|cs q u extr us red|cs q u extr us call0|
    cs q u s extr us call0 go];
    destruct (I.extract_sound _ _ _ _ extr x g) as [all eq];
    pose proof (X.units_keep _ _ us x (logical_rows _ _ _ all)) as fit.
  - exact fit.
  - exact (D.reduce_sound _ _ _ _ red x fit eq).
  - exact (call_preserves _ _ _ _ _ _ call0 x all eq blank fit).
  - exact (after_excludes _ _ _ _ go (extract_scope _ _ _ _ extr) x all
       (call_preserves _ _ _ _ _ _ call0 x all eq blank fit)).
Qed.

(* A returned call is described only on its negative branch. No SAT
   witness, clock, ranking heuristic or proof of totality is assumed. *)
Inductive Observation (n:nat) (raw:Rows) : option bool -> Prop :=
| Skipped : Observation n raw None
| Positive : Observation n raw (Some true)
| Negative : SolveFalse n raw -> Observation n raw (Some false).
Definition Reply n raw build :=
  exists path result seen z, In path (A.paths build) /\
    A.run path result = Some (seen,z) /\ A.decode build z = A.UNSAT /\
    Observation n raw seen.
Lemma reply_excludes : forall n raw build, Reply n raw build ->
  forall x, W.core n raw x -> False.
Proof.
  intros n raw build [path [result [seen [z [p [r [negative tr]]]]]]].
  destruct (A.unsat_origin _ _ _ _ _ p r negative) as [_ e]. subst seen.
  inversion tr as [| | bad]. exact (solve_excludes _ _ bad).
Qed.
Module H := RewriteRef.
Definition Origins (f:F.Formula) (put:H.Link) :=
  forall i j d, put i j d -> exists a b,
    H.made f (i,a) (j,b) /\ H.made f (i,negb a) (j,negb b) /\ d=negb (xorb a b).
Inductive Fallback (n:nat) (f:F.Formula) (build:A.Build) : Prop :=
| Plain : forall raw, Forall2 (W.encoded n) f raw ->
    Reply n raw build -> Fallback n f build
| Rewritten : forall put active r seen raw, Origins f put ->
    H.trace put active r seen ->
    Forall2 (W.encoded n) (F.rewrite (H.total r) f) raw ->
    Reply n raw build -> Fallback n f build
| Contradictory : forall put active r seen i j d s b t, Origins f put ->
    H.trace put active r seen -> r i = Some (active,s) -> H.adj put i j d ->
    r j = Some (b,t) -> (b,t) <> (active,xorb s d) -> Fallback n f build.

Theorem no_false_unsat : forall n f build, Fallback n f build ->
  forall x, F.models x f -> False.
Proof.
  intros n f build trace x g.
  destruct trace as [raw enc answer|put active r seen raw edges tr enc answer|
      put active r seen i j d s b t edges tr ri arc rj mismatch].
  - exact (reply_excludes _ _ _ answer x (proj2 (W.packed_list _ _ _ enc x) g)).
  - pose proof (H.traced_paths f put edges active r seen tr) as justified.
    exact (reply_excludes _ _ _ answer x (proj2 (W.packed_list _ _ _ enc x)
       (F.original_projects f _ justified x g))).
  - apply (H.mismatch_unsat f put edges active r seen i j d s b t tr ri arc rj mismatch).
    exists x. exact g.
Qed.
Theorem uniform_exclusion : forall n f,
  (Fallback n f A.Unified64 \/ Fallback n f A.Unified128 \/
   Fallback n f A.NativeFast \/ Fallback n f A.NativeAdapter) -> ~ F.sat f.
Proof.
  intros n f branches [x g]. destruct branches as [a|[a|[a|a]]];
    exact (no_false_unsat _ _ _ a x g).
Qed.
Print Assumptions extract_scope.
Print Assumptions call_preserves.
Print Assumptions commitment.
Print Assumptions search_excludes.
Print Assumptions matched_trace.
Print Assumptions after_excludes.
Print Assumptions solve_excludes.
Print Assumptions reply_excludes.
Print Assumptions no_false_unsat.
Print Assumptions uniform_exclusion.
End FallbackUnsat.

(* Low-level effects shared by the two solve paths. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module MemoryLink.
Module E := ExtendProof.
Module I := NegativeInitial.
Module X := NegativeExtend.
Module B := FallbackUnsat.
Module W := WitnessRef.
Module S := NegativeSearch.
Module P := NegativeRepair.
Definition Clear (a:E.Word) (r:nat) : E.Word :=
  fun i => andb (a i) (negb (Nat.eqb i r)).
Definition At (r:nat) (v:bool) (p:E.Word) : E.Word :=
  fun t => if Nat.eq_dec t r then v else p t.
Definition row2 (i j:nat) (u z:bool) : W.Packed :=
  ((fun t => orb (Nat.eqb t i) (Nat.eqb t j)),
   (fun t => orb (andb (Nat.eqb t i) u) (andb (Nat.eqb t j) z))).
Lemma row2_bits : forall n i j u z, i<n -> j<n -> i<>j ->
  I.Two n i j u z (fst (row2 i j u z)) (snd (row2 i j u z)).
Proof.
  intros n i j u z a b diff. unfold I.Two,row2. simpl.
  rewrite (proj2 (Nat.eqb_neq i j) diff), (proj2 (Nat.eqb_neq j i) (not_eq_sym diff)).
  rewrite !Nat.eqb_refl. destruct u,z; simpl; repeat split; try assumption; reflexivity.
Qed.
Lemma append_bounded : forall n cs c, B.Within n cs ->
  (forall i, fst c i=true -> i<n) -> B.Within n (cs++[c]).
Proof.
  intros n cs c h bound d mem. apply in_app_or in mem.
  destruct mem as [p|[e|p]]. exact (h d p). subst d. exact bound. contradiction.
Qed.
Lemma row2_bounded : forall n cs i j u z, i<n -> j<n -> B.Within n cs ->
  B.Within n (cs++[row2 i j u z]).
Proof.
  intros n cs i j u z a b h. apply append_bounded. exact h.
  intros t mask. apply orb_true_iff in mask. destruct mask as [p|p].
  - apply Nat.eqb_eq in p. subst t. exact a.
  - apply Nat.eqb_eq in p. subst t. exact b.
Qed.
(* Support table obtained by OR-ing the occupied slot for each row read.
   Reading a sorted copy is permitted. Multiplicity and order are arbitrary. *)
Fixpoint slots (i j:nat) (z:option nat) (words:list E.Word) : I.Pattern -> Prop :=
  match words with
  | [] => fun _ => False
  | w::rest => fun p => slots i j z rest p \/ I.coords i j z w=p
  end.
Definition Reads (cs:B.Rows) (i j:nat) z :=
  Forall (fun w => In (I.mask i j z,w) cs).
Lemma table : forall cs i j z words, Reads cs i j z words ->
  I.Gather cs i j z (slots i j z words).
Proof.
  intros cs i j z words h. induction h as [|w ws mem rest ih].
  - exact (I.Zero cs i j z).
  - exact (I.Insert cs i j z _ w ih mem).
Qed.
Lemma slots_bounded : forall n i j z, I.inside n i j z ->
  forall t, I.mask i j z t=true -> t<n.
Proof.
  intros n i j z [a [b c]] t h. unfold I.mask,E.Sum,I.pin in h.
  destruct (Nat.eqb t i) eqn:ti.
  - apply Nat.eqb_eq in ti. subst t. exact a.
  - destruct (Nat.eqb t j) eqn:tj.
    + apply Nat.eqb_eq in tj. subst t. exact b.
    + destruct z as [k|]; simpl in h; [|discriminate].
      unfold I.pin in h. destruct (Nat.eqb t k) eqn:tk; [|discriminate].
      apply Nat.eqb_eq in tk. subst t. exact c.
Qed.

(* Output log of the extraction loops. Insertions are described by two
   occupied slots, not by an entailment premise. *)
Inductive Log (n:nat) (raw:B.Rows) : B.Rows -> S.DB -> Prop :=
| Begin : Log n raw raw []
| EmitPair : forall cs q i j k ws r bad, Log n raw cs q ->
   I.inside n i j (Some k) -> Reads cs i j (Some k) ws ->
   I.mask i j (Some k) r=true ->
   (forall b, slots i j (Some k) ws (I.coords i j (Some k) (At r b bad))) ->
   Log n raw (cs++[(Clear (I.mask i j (Some k)) r,bad)]) q
| EmitEquation : forall cs q i j z ws rhs, Log n raw cs q ->
   I.inside n i j z -> Reads cs i j z ws ->
   I.required z rhs (slots i j z ws) ->
   Log n raw cs (q++[(I.mask i j z,rhs)]).
Theorem extraction : forall n raw cs q, Log n raw cs q -> B.Within n raw ->
  I.Extract n raw cs q /\ B.Within n cs.
Proof.
  intros n raw cs q h bounded.
  induction h as [|cs q i j k ws r bad tr [core bn] idx read atR hits|
                   cs q i j z ws rhs tr [core bn] idx read hits].
  - split. constructor. exact bounded.
  - split.
    + eapply I.AddPair. exact core. eapply (I.table_parents cs i j (Some k)
         _ _ _ r (table _ _ _ _ _ read) atR).
      * intros t active other. unfold Clear.
        rewrite active,(proj2 (Nat.eqb_neq t r) other). reflexivity.
      * exact hits.
    + apply append_bounded. exact bn. intros t active.
      apply andb_true_iff in active. exact (slots_bounded n i j (Some k) idx t (proj1 active)).
  - split.
    + exact (I.AddParity n raw cs q i j z _ rhs core idx (table _ _ _ _ _ read) hits).
    + exact bn.
Qed.
(* A call that used the old watch table can be replayed in the abstract
   relation after a new row has been appended. No erased clause is allowed. *)
Lemma registered_larger : forall cs w, X.watched cs w ->
  forall extra, X.watched (cs++extra) w.
Proof.
  intros cs w h. induction h as [|w i b c tr ih mem]; intro extra.
  - constructor.
  - apply X.PushWatch. apply ih. apply in_or_app. left. exact mem.
Qed.
Lemma reuse : forall n cs s i u a, B.probe n cs s i u (Some a) ->
  forall extra, B.probe n (cs++extra) s i u (Some a).
Proof.
  intros n cs s i u a [w [r e]] extra. exists w. split.
  exact (registered_larger _ _ r extra). exact e.
Qed.

(* A simulation of successful repair certificates in a more concrete
   extension relation can be transported into the checked repair semantics. *)
Section Transport.
Variable cs:B.Rows.
Variables ext ext' : E.State -> E.State -> option E.State -> Prop.
Hypothesis lift : forall a d o, ext a d o -> ext' a d o.
Lemma refute_map : forall s d, P.Refute ext s d -> P.Refute ext' s d.
Proof.
  intros s d tr. induction tr as [s q bad|s q a i ok left il right ir].
  - apply P.Miss. exact (lift _ _ _ bad).
  - eapply P.Both. exact (lift _ _ _ ok). exact il. exact ir.
Qed.
Lemma scan_map : forall s m v flip, P.Safe cs ext s m v flip -> P.Safe cs ext' s m v flip.
Proof.
  intros s m v flip h. unfold P.Safe in *.
  apply Forall_forall. intros c mem.
  pose proof (proj1 (Forall_forall _ _) h c mem) as row.
  destruct row as [none|nf hit|conf|pr].
  - apply P.Untouched. exact none.
  - apply P.SetTrue. exact nf. exact hit.
  - apply P.Clashes. exact conf.
  - apply P.Proved. exact (refute_map _ _ pr).
Qed.
Lemma repair_map : forall s d k t, P.Repair cs ext s d k t -> P.Repair cs ext' s d k t.
Proof.
  intros s d k t h. induction h as [s d k t kind scan|s d k t g a b e f kept left right proof ih].
  - exact (P.Leaf cs ext' s d k t kind (scan_map _ _ _ _ scan)).
  - refine (P.Guard cs ext' s d k t g a b e f kept _ _ _).
    + intro j. exact (lift _ _ _ (left j)).
    + intros j u r. exact (lift _ _ _ (right j u r)).
    + exact ih.
Qed.
Lemma attempt_map : forall s success u, P.Attempt cs ext s success u ->
  P.Attempt cs ext' s success u.
Proof.
  intros s success u h. destruct h as [s|s t v a b left right proof].
  - constructor.
  - exact (P.Commit cs ext' s t v a b (lift _ _ _ left) (lift _ _ _ right)
       (repair_map _ _ _ _ proof)).
Qed.
End Transport.
Print Assumptions extraction.
Print Assumptions reuse.
Print Assumptions attempt_map.
End MemoryLink.

Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module PairLink.
Module S := NegativeSearch.
Module B := FallbackUnsat.
Module E := ExtendProof.
Module M := MemoryLink.
Definition CallType := nat -> B.Rows -> S.DB -> E.State -> E.State -> option E.State -> Prop.
Inductive PC :=
| Outer
| First (i:nat) (value:bool)
| More (i:nat) (value:bool) (cached:E.State)
| Opposite (i:nat) (value:bool).
Definition Result := option (B.Rows * E.State).
Section Walk.
Variable call:CallType.
Variable n:nat.
Definition test cs s i bit answer := call n cs [] s (S.ask i bit) answer.
(* One first probe can be followed by many successful clause additions.
   No new first call is silently inserted when the clause vector grows.
   Timers, budget, scan order and side-effect-free trials may be erased. *)
Inductive Code : B.Rows -> E.State -> PC -> Result -> Prop :=
| Done : forall cs s, Code cs s Outer (Some (cs,s))
| Start : forall cs s i u z, Code cs s (First i u) z -> Code cs s Outer z
| Drop : forall cs s i u a z, Code cs s Outer z -> Code cs s (More i u a) z
| NoFirst : forall cs s i u z, test cs s i u None ->
    Code cs s (Opposite i u) z -> Code cs s (First i u) z
| FirstOK : forall cs s i u a z, test cs s i u (Some a) ->
    Code cs s (More i u a) z -> Code cs s (First i u) z
| BothFail : forall cs s i u a j z, test cs a j false None -> test cs a j true None ->
    Code cs s (Opposite i u) z -> Code cs s (More i u a) z
| Push : forall cs s i u a j (zero:bool) alive z, i<n -> j<n -> i<>j ->
    test cs a j false (if zero then Some alive else None) ->
    test cs a j true (if zero then None else Some alive) ->
    Code (cs++[M.row2 i j u zero]) s (More i u a) z ->
    Code cs s (More i u a) z
| Conflict : forall cs s i u, test cs s i (negb u) None ->
    Code cs s (Opposite i u) None
| ForceOther : forall cs s i u b z, test cs s i (negb u) (Some b) ->
    Code cs b Outer z -> Code cs s (Opposite i u) z.
Definition saved (cs:B.Rows) (s:E.State) (pc:PC) :=
  match pc with
  | More i u a => B.probe n cs s i u (Some a)
  | Opposite i u => B.DeadSide n cs s i u
  | _ => True
  end.
Definition ranged (z:Result) :=
  match z with None => True | Some (cs,_) => B.Within n cs end.
Hypothesis sound : forall cs q s d o, call n cs q s d o -> B.call n cs q s d o.
Lemma simulation : forall cs s pc z, Code cs s pc z -> saved cs s pc ->
  B.Within n cs -> B.Matched n cs s z /\ ranged z.
Proof.
  intros cs s pc z h.
  induction h as [cs s|cs s i u z tr ih|cs s i u a z tr ih|cs s i u z failed tr ih|
    cs s i u a z ok tr ih|cs s i u a j z l r tr ih|
    cs s i u a j zero alive z ti tj diff l r tr ih|
    cs s i u bad|cs s i u b z act tr ih]; intros cache bound.
  - split. constructor. exact bound.
  - exact (ih I bound).
  - exact (ih I bound).
  - exact (ih (B.Alone n cs s i u (sound _ _ _ _ _ failed)) bound).
  - exact (ih (sound _ _ _ _ _ ok) bound).
  - exact (ih (B.TwoWays n cs s i u a j cache (sound _ _ _ _ _ l)
       (sound _ _ _ _ _ r)) bound).
  - assert (dead : B.probe n cs a j zero None).
    { destruct zero. exact (sound _ _ _ _ _ r). exact (sound _ _ _ _ _ l). }
    destruct (ih (M.reuse n cs s i u a cache [M.row2 i j u zero])
       (M.row2_bounded n cs i j u zero ti tj bound)) as [later width].
    split.
    + exact (B.Insert n cs s i u a j zero (fst (M.row2 i j u zero)) (snd (M.row2 i j u zero)) z cache dead
        (M.row2_bits n i j u zero ti tj diff) later).
    + exact width.
  - split. exact (B.PairDead n cs s i u cache (sound _ _ _ _ _ bad)). exact I.
  - destruct (ih I bound) as [later width]. split.
    exact (B.SetOther n cs s i u b z cache (sound _ _ _ _ _ act) later). exact width.
Qed.
End Walk.
Print Assumptions simulation.
End PairLink.

(* Translation of the two solve() command sequences. Negative slices erase
   logging, successful accept exits and finite stutters with no effect.
   Code paths that cannot return false need no representation here. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module EngineLink.
Module B := FallbackUnsat.
Module S := NegativeSearch.
Module D := NegativeReduce.
Module X := NegativeExtend.
Module E := ExtendProof.
Module M := MemoryLink.
Module P := PairLink.
Inductive Cmd := Derive | UnitLoop | TryAlgebra | Initialize | PairLoop | TailCall.
(* BEGIN source lowering *)
Definition UnifiedCode := [Derive; UnitLoop; TryAlgebra; Initialize; TailCall].
Definition MatchedCode := [Derive; UnitLoop; TryAlgebra; Initialize; PairLoop; TailCall].
(* END source lowering *)
Definition code (native:bool) := if native then MatchedCode else UnifiedCode.
Definition ReduceType := nat -> E.State -> S.DB -> option E.State -> Prop.
Definition UnitType := B.Rows -> option E.State -> Prop.
Definition SearchType := nat -> B.Rows -> bool -> S.DB -> E.State -> S.DB -> Prop.
Section Paths.
Variable red:ReduceType.
Variable units:UnitType.
Variable call:P.CallType.
Variable search:SearchType.
Variable n:nat.
Variable native:bool.
Fixpoint Exec (prog:list Cmd) (cs:B.Rows) (q:S.DB) (s:E.State) : Prop :=
  match prog with
  | [] => False
  | Derive::rest => exists ds eq, M.Log n cs ds eq /\ Exec rest ds eq s
  | UnitLoop::rest => exists out, units cs out /\
      match out with None => True | Some a => Exec rest cs q a end
  | TryAlgebra::rest =>
      (q=[] /\ Exec rest cs q s) \/
      (exists out, red n s q out /\
         match out with None => True | Some _ => Exec rest cs q s end)
  | Initialize::rest => exists out, call n cs q X.blank s out /\
      match out with None => True | Some a => Exec rest cs q a end
  | PairLoop::rest =>
      Exec rest cs q s \/
      (q=[] /\ exists out, P.Code call n cs s P.Outer out /\
         match out with None => True | Some (ds,t) => Exec rest ds q t end)
  | TailCall::_ => exists last, search n cs native q s last
  end.
Hypothesis reduce_ok : forall a q o, red n a q o -> D.Run n a q o.
Hypothesis units_ok : forall cs o, units cs o -> X.units cs X.blank o.
Hypothesis call_ok : forall cs q s d o, call n cs q s d o -> B.call n cs q s d o.
Hypothesis search_ok : forall cs q s last, search n cs native q s last ->
  B.Search n cs true q s last.

Lemma tail : forall cs q s, B.Within n cs -> Exec [TailCall] cs q s ->
  B.AfterInit n cs q s.
Proof.
  intros cs q s width [last run].
  exact (B.Ordinary n cs q s last width (search_ok _ _ _ _ run)).
Qed.
Lemma pair_loop : forall cs q s, B.Within n cs ->
  Exec [PairLoop; TailCall] cs q s -> B.AfterInit n cs q s.
Proof.
  intros cs q s width [skip|[empty [o [go outcome]]]].
  - exact (tail cs q s width skip).
  - destruct (P.simulation call n call_ok cs s P.Outer o go I width) as [tr bound].
    subst q. destruct o as [[ds t]|].
    + destruct outcome as [last run].
      exact (B.MatchedSearch n cs [] s ds t last eq_refl tr bound (search_ok _ _ _ _ run)).
    + exact (B.MatchedDead n cs [] s eq_refl tr).
Qed.
Definition suffix := if native then [PairLoop;TailCall] else [TailCall].
Lemma after : forall cs q s, B.Within n cs -> Exec suffix cs q s -> B.AfterInit n cs q s.
Proof.
  intros cs q s width. unfold suffix. destruct (Bool.bool_dec native true) as [eq|neq].
  - replace (if native then [PairLoop;TailCall] else [TailCall]) with [PairLoop;TailCall]
      by (rewrite eq; reflexivity). apply pair_loop. exact width.
  - assert (e : native=false). { destruct native; [contradiction|reflexivity]. }
    replace (if native then [PairLoop;TailCall] else [TailCall]) with [TailCall]
      by (rewrite e; reflexivity). apply tail. exact width.
Qed.
Lemma layout : code native = Derive::UnitLoop::TryAlgebra::Initialize::suffix.
Proof. unfold code,suffix. destruct native; reflexivity. Qed.
Theorem solve_refines : forall raw, B.Within n raw ->
  Exec (code native) raw [] X.blank -> B.SolveFalse n raw.
Proof.
  intros raw range execution. rewrite layout in execution.
  destruct execution as [cs [q [extract [u [scan next]]]]].
  destruct (M.extraction n raw cs q extract range) as [log bounds].
  pose proof (units_ok _ _ scan) as one.
  destruct u as [s|].
  - assert (init : Exec (Initialize::suffix) cs q s -> B.SolveFalse n raw).
    { intros [o [do_init rest]]. pose proof (call_ok _ _ _ _ _ do_init) as result.
      destruct o as [a|].
      - exact (B.Later n raw cs q s a log one result (after cs q a bounds rest)).
      - exact (B.InitialDead n raw cs q s log one result). }
    destruct next as [[emp rest]|[o [reduce rest]]].
    + exact (init rest).
    + destruct o as [a|]. exact (init rest).
      exact (B.ReductionDead n raw cs q s log one (reduce_ok _ _ _ reduce)).
  - exact (B.UnitDead n raw cs q log one).
Qed.
End Paths.
Print Assumptions pair_loop.
Print Assumptions solve_refines.
End EngineLink.

(* Effect of the packing loops on a flat array of machine words. The
   accumulator path and the direct writes share only their logical bit view. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module PackingLink.
Module F := NativeRewrite.
Module W := WitnessRef.
Import ListNotations.
Definition Memory := nat -> nat -> bool.
Definition clear : Memory := fun _ _ => false.
Definition Bound n (c:F.Row) := Forall (fun x => fst x < n) c.
Definition Normal (n:nat) (c:F.Row) := Bound n c /\ NoDup (map (@fst nat bool) c).
Definition plane (r:nat) (b:bool) := r+r+(if b then 1 else 0).
Lemma plane_tag : forall r a b, plane r a = plane r b -> a=b.
Proof.
  intros r a b h. unfold plane in h. apply Nat.add_cancel_l in h.
  destruct a,b; try reflexivity; discriminate h.
Qed.
Lemma plane_next : forall r b, plane r b < S r + S r.
Proof.
  intros r b. unfold plane. rewrite Nat.add_succ_l,Nat.add_succ_r.
  destruct b.
  - rewrite Nat.add_1_r. exact (Nat.lt_succ_diag_r _).
  - rewrite Nat.add_0_r. apply Nat.lt_succ_r. apply Nat.le_succ_diag_r.
Qed.
Lemma plane_less : forall r b s a, r<s -> plane r b < plane s a.
Proof.
  intros r b s a lt.
  apply (Nat.lt_le_trans _ _ _ (plane_next r b)).
  apply (Nat.le_trans _ (s+s) _ (Nat.add_le_mono _ _ _ _ lt lt)).
  exact (Nat.le_add_r (s+s) (if a then 1 else 0)).
Qed.
Lemma plane_key : forall r b s a, plane r b = plane s a -> r=s /\ b=a.
Proof.
  intros r b s a same. destruct (Nat.lt_trichotomy r s) as [lt|[eq|gt]].
  - exfalso. exact (Nat.lt_neq _ _ (plane_less r b s a lt) same).
  - subst s. exact (conj eq_refl (plane_tag r b a same)).
  - exfalso. exact (Nat.lt_neq _ _ (plane_less s a r b gt) (eq_sym same)).
Qed.
Section Buffer.
Variables d k n:nat.
Hypothesis positive : d <> 0.
Hypothesis fit : n <= d*k.
Definition base (r:nat) (b:bool) := k * plane r b.
Definition index r b i := base r b + i/d.
Definition peek (m:Memory) r b i :=
  if i <? d*k then m (index r b i) (i mod d) else false.
Definition set (m:Memory) r b i : Memory :=
  fun p j => if Nat.eqb p (index r b i) && Nat.eqb j (i mod d) then true else m p j.
Definition push (m:Memory) r i (s:bool) :=
  let u := set m r false i in if s then set u r true i else u.
Lemma unique_slot : forall r b i s a j,
  i<d*k -> j<d*k -> index r b i = index s a j -> i mod d = j mod d ->
  r=s /\ b=a /\ i=j.
Proof.
  intros r b i s a j ib jb e l.
  assert (same : plane r b = plane s a).
  { pose proof (Nat.div_unique _ k _ _ (Nat.Div0.div_lt_upper_bound i d k ib)
                   (eq_refl (index r b i))) as x.
    pose proof (Nat.div_unique _ k _ _ (Nat.Div0.div_lt_upper_bound j d k jb)
                   (eq_refl (index s a j))) as y.
    rewrite e in x. exact (eq_trans x (eq_sym y)). }
  assert (ra : r=s /\ b=a).
  { exact (plane_key _ _ _ _ same). }
  unfold index,base in e. rewrite same in e. apply Nat.add_cancel_l in e.
  split. exact (proj1 ra). split. exact (proj2 ra).
  rewrite (Nat.div_mod i d positive), (Nat.div_mod j d positive), e, l. reflexivity.
Qed.
Lemma set_get : forall m r b i, i<n ->
   peek (set m r b i) r b i = true.
Proof.
  intros m r b i g. unfold peek,set.
  rewrite (proj2 (Nat.ltb_lt i (d*k)) (Nat.lt_le_trans _ _ _ g fit)).
  rewrite !Nat.eqb_refl. reflexivity.
Qed.
Lemma set_other : forall m r b i s a j, i<n ->
  (r=s -> b=a -> i=j -> False) ->
   peek (set m r b i) s a j = peek m s a j.
Proof.
  intros m r b i s a j g diff. unfold peek,set.
  destruct (j <? d*k) eqn:jg; [|reflexivity].
  destruct (Nat.eqb (index s a j) (index r b i) && Nat.eqb (j mod d) (i mod d)) eqn:both.
  - apply andb_true_iff in both. destruct both as [u v].
    apply Nat.eqb_eq in u. apply Nat.eqb_eq in v. apply Nat.ltb_lt in jg.
    destruct (unique_slot s a j r b i jg (Nat.lt_le_trans _ _ _ g fit) u v) as [x [y z]].
    exfalso. exact (diff (eq_sym x) (eq_sym y) (eq_sym z)).
  - reflexivity.
Qed.
Definition Low (p:bool -> nat -> bool) :=
  forall i, p false i = false -> p true i = false.
Definition Cell (p:bool -> nat -> bool) (i:nat) (b:bool) :=
  p false i = true /\ p true i = b.
Definition View (m:Memory) r := peek m r.
Definition acc := bool -> nat -> bool.
Definition put (p:acc) i (b:bool) : acc :=
   fun a j => p a j || (Nat.eqb i j && (if a then b else true)).
Definition empty : acc := fun _ _ => false.
Lemma push_refines : forall m r i b, i<n -> forall a j,
  View (push m r i b) r a j = put (View m r) i b a j.
Proof.
  intros m r i b g a j. unfold View,push,put.
  destruct (Nat.eq_dec i j) as [eq|neq].
  - subst j. rewrite Nat.eqb_refl. destruct b,a; simpl andb.
    + rewrite set_get by exact g. symmetry. apply orb_true_r.
    + rewrite set_other by (first [exact g|intros;discriminate]).
      rewrite set_get by exact g. symmetry. apply orb_true_r.
    + rewrite set_other by (first [exact g|intros;discriminate]). symmetry. apply orb_false_r.
    + rewrite set_get by exact g. symmetry. apply orb_true_r.
  - rewrite (proj2 (Nat.eqb_neq _ _) neq). simpl andb. rewrite orb_false_r.
    destruct b; repeat rewrite set_other by (first [exact g|intros;contradiction]); reflexivity.
Qed.
Fixpoint python (p:acc) (c:F.Row) : acc :=
  match c with [] => p | (i,b)::tail => python (put p i b) tail end.
Fixpoint direct (m:Memory) (r:nat) (c:F.Row) : Memory :=
  match c with [] => m | (i,b)::tail => direct (push m r i b) r tail end.
Lemma put_clean : forall p i b, Low p -> Low (put p i b).
Proof.
  intros p i b clean j. unfold put.
  destruct (Nat.eqb i j); simpl.
  - rewrite orb_true_r. discriminate.
  - rewrite !orb_false_r. apply clean.
Qed.
Lemma put_cell : forall p i b, Low p -> p false i=false -> forall j z,
  Cell (put p i b) j z <-> (i,b)=(j,z) \/ Cell p j z.
Proof.
  intros p i b clean zero j z. unfold Cell,put.
  destruct (Nat.eq_dec i j) as [eq|neq].
  - subst j. rewrite Nat.eqb_refl,zero,(clean i zero). simpl.
    split. intros [_ e]. subst z. auto.
    intros [e|[bad _]]. inversion e; auto. discriminate.
  - rewrite (proj2 (Nat.eqb_neq _ _) neq). simpl andb. rewrite !orb_false_r.
    split. auto. intros [e|h]. inversion e. contradiction. exact h.
Qed.
Lemma accumulate : forall c p, Normal n c -> Low p ->
  (forall i b, In (i,b) c -> p false i=false) ->
  forall j z, Cell (python p c) j z <-> In (j,z) c \/ Cell p j z.
Proof.
  induction c as [|[i b] tail ih]; intros p [range dup] low fresh j z.
  - simpl. tauto.
  - inversion dup as [|u vs unique rest]; subst.
    inversion range as [|u vs head bounded]; subst.
    assert (empty_i : p false i=false). { apply (fresh i b). left. reflexivity. }
    assert (other : forall y v, In (y,v) tail -> put p i b false y=false).
    { intros y v mem. unfold put. rewrite (fresh y v (or_intror mem)).
      assert (neq : i<>y).
      { intros e. subst y. apply unique. apply in_map_iff. exists (i,v).
        split; [reflexivity|exact mem]. }
      rewrite (proj2 (Nat.eqb_neq _ _) neq). reflexivity. }
    cbn [python].
    rewrite (ih _ (conj bounded rest) (put_clean _ _ _ low) other).
    rewrite (put_cell _ _ _ low empty_i). simpl. tauto.
Qed.
Lemma equivalent : forall c m r (p:acc), Bound n c ->
  (forall a j, View m r a j=p a j) ->
  forall a j, View (direct m r c) r a j=python p c a j.
Proof.
  induction c as [|[i b] tail ih]; intros m r p bounded eq a j.
  - exact (eq a j).
  - inversion bounded as [|u vs g rest]; subst.
    apply (ih (push m r i b) r (put p i b) rest).
    intros q z. rewrite push_refines by exact g. unfold put. rewrite eq. reflexivity.
Qed.
Lemma row_frame : forall c m r s, Bound n c -> r<>s ->
  forall a j, View (direct m r c) s a j=View m s a j.
Proof.
  induction c as [|[i b] tail ih]; intros m r s bounded neq a j.
  - reflexivity.
  - inversion bounded as [|u vs g rest]; subst. simpl in g. cbn [direct].
    rewrite (ih _ _ _ rest neq). unfold View,push.
    destruct b; repeat rewrite set_other by (first [exact g|intros;contradiction]); reflexivity.
Qed.

(* Python serializes the accumulator in order by 64-bit word, starting
   at the low limb. The constructor supplies d=64 and k=1,2 or 4. *)
Definition export (m:Memory) r (p:acc) : Memory :=
  fun w l =>
    let a := w/k in
    if Nat.eqb a (plane r false) then p false (d*(w mod k)+l)
    else if Nat.eqb a (plane r true) then p true (d*(w mod k)+l)
    else m w l.
Lemma loc : forall r b i, i<d*k ->
  index r b i / k = plane r b /\ index r b i mod k=i/d.
Proof.
  intros r b i h. pose proof (Nat.Div0.div_lt_upper_bound _ _ _ h) as lt.
  split; symmetry. exact (Nat.div_unique _ _ _ _ lt (eq_refl (index r b i))).
  exact (Nat.mod_unique _ _ _ _ lt (eq_refl (index r b i))).
Qed.
Lemma export_reads : forall m r p a j, j<d*k ->
  View (export m r p) r a j=p a j.
Proof.
  intros m r p a j h. unfold View,peek,export.
  rewrite (proj2 (Nat.ltb_lt _ _) h).
  destruct (loc r a j h) as [w l]. rewrite w,l,<- (Nat.div_mod j d positive).
  destruct a.
  - assert (neq : plane r true <> plane r false). { intro e. pose proof (plane_tag _ _ _ e) as hfalse. discriminate hfalse. }
    rewrite (proj2 (Nat.eqb_neq _ _) neq),Nat.eqb_refl. reflexivity.
  - rewrite Nat.eqb_refl. reflexivity.
Qed.
Lemma export_other : forall m r s p, r<>s ->
  forall a j, View (export m r p) s a j = View m s a j.
Proof.
  intros m r s p neq a j. unfold View,peek,export.
  destruct (j <? d*k) eqn:h; [|reflexivity]. apply Nat.ltb_lt in h.
  rewrite (proj1 (loc s a j h)).
  assert (diff : forall b, plane s a <> plane r b).
  { intros b same. exact (neq (eq_sym (proj1 (plane_key _ _ _ _ same)))). }
  rewrite (proj2 (Nat.eqb_neq _ _) (diff false)),(proj2 (Nat.eqb_neq _ _) (diff true)).
  reflexivity.
Qed.

Definition emit (cpp:bool) (m:Memory) r (c:F.Row) :=
  if cpp then direct m r c else export m r (python empty c).
Definition CleanFrom m r := forall s, r <= s -> forall a i, View m s a i=false.
Fixpoint fill (cpp:bool) (m:Memory) r (f:F.Formula) : Memory :=
  match f with
  | [] => m
  | c::cs => fill cpp (emit cpp m r c) (S r) cs
  end.
Definition load (m:Memory) r : W.Packed := (View m r false, View m r true).
Fixpoint readback (m:Memory) (r count:nat) : list W.Packed :=
  match count with 0 => [] | S t => load m r :: readback m (S r) t end.
Lemma emit_exact : forall cpp m r c, Normal n c -> CleanFrom m r ->
  forall a j, j < d*k -> View (emit cpp m r c) r a j=python empty c a j.
Proof.
  intros [] m r c [range unique] clean a j h.
  - exact (equivalent c m r empty range (clean r (Nat.le_refl _)) a j).
  - apply export_reads. exact h.
Qed.
Lemma emit_frame : forall cpp m r c s, Normal n c -> r<>s ->
  forall a j, View (emit cpp m r c) s a j=View m s a j.
Proof.
  intros [] m r c s [range _] neq.
  - exact (row_frame c m r s range neq).
  - exact (export_other m r s _ neq).
Qed.
Lemma earlier : forall cpp f m r s, Forall (Normal n) f -> s<r ->
  forall a j, View (fill cpp m r f) s a j=View m s a j.
Proof.
  intros cpp f m r s h. revert m r.
  induction h as [|c f norm rest ih]; intros m r lt a j.
  - reflexivity.
  - cbn [fill]. rewrite (ih _ _ (Nat.lt_trans _ _ _ lt (Nat.lt_succ_diag_r r))).
    apply emit_frame. exact norm. intro eq. exact (Nat.lt_neq _ _ lt (eq_sym eq)).
Qed.
Lemma reads : forall cpp f m r, Forall (Normal n) f -> CleanFrom m r ->
  Forall2 (W.encoded n) f (readback (fill cpp m r f) r (length f)).
Proof.
  intros cpp f m r h. revert m r. induction h as [|c f norm rest ih]; intros m r clean.
  - constructor.
  - cbn [fill length readback]. constructor.
    + intros i b. change (In (i,b) c <-> i<n /\
        View (fill cpp (emit cpp m r c) (S r) f) r false i=true /\
        View (fill cpp (emit cpp m r c) (S r) f) r true i=b).
      rewrite !earlier by (first [exact rest|exact (Nat.lt_succ_diag_r _)]).
      assert (lo : Low empty). { intros j zero. reflexivity. }
      assert (fr : forall j y, In (j,y) c -> empty false j=false).
      { intros. reflexivity. }
      pose proof (accumulate c empty norm lo fr i b) as h.
      split.
      * intros item. assert (small:i<n).
        { exact ((proj1 (Forall_forall _ _)) (proj1 norm) (i,b) item). }
        split. exact small. rewrite !emit_exact by (first [exact norm|exact clean|exact (Nat.lt_le_trans _ _ _ small fit)]).
        exact (proj2 h (or_introl item)).
      * intros [small pair].
        rewrite !emit_exact in pair by (first [exact norm|exact clean|exact (Nat.lt_le_trans _ _ _ small fit)]).
        destruct (proj1 h pair) as [inside|[bad _]]. exact inside. discriminate bad.
    + apply ih. intros s lt a j.
      rewrite emit_frame by (first [exact norm|exact (Nat.lt_neq _ _ lt)]).
      exact (clean s (Nat.lt_le_incl _ _ lt) a j).
Qed.
Lemma in_range : forall cpp f m r, Forall (Normal n) f -> CleanFrom m r ->
  forall q, In q (readback (fill cpp m r f) r (length f)) ->
  forall i, fst q i=true -> i<n.
Proof.
  intros cpp f m r h. revert m r.
  induction h as [|c f norm rest ih]; intros m r clean q inside i hit.
  - contradiction.
  - cbn [fill length readback] in inside. destruct inside as [eq|later].
    + subst q. change (View (fill cpp (emit cpp m r c) (S r) f) r false i=true) in hit.
      rewrite earlier in hit by (first [exact rest|exact (Nat.lt_succ_diag_r _)]).
      assert (small : i<d*k).
      { unfold View,peek in hit. destruct (i <? d*k) eqn:g.
        apply Nat.ltb_lt. exact g. discriminate hit. }
      rewrite (emit_exact _ _ _ _ norm clean _ _ small) in hit.
      assert (lo : Low empty). { intros j zero. reflexivity. }
      assert (fr : forall j y, In (j,y) c -> empty false j=false).
      { intros. reflexivity. }
      pose proof (accumulate c empty norm lo fr i (python empty c true i)) as ok.
      destruct (proj1 ok (conj hit eq_refl)) as [mem|[absurd _]].
      * exact ((proj1 (Forall_forall _ _)) (proj1 norm) (i,python empty c true i) mem).
      * discriminate absurd.
    + refine (ih _ _ _ q later i hit). intros s lt a j.
      rewrite emit_frame by (first [exact norm|exact (Nat.lt_neq _ _ lt)]).
      exact (clean s (Nat.lt_le_incl _ _ lt) a j).
Qed.
End Buffer.
Definition Pack (n:nat) (f:F.Formula) (raw:list W.Packed) :=
  exists (k:nat) (cpp:bool), (k=1 \/ k=2 \/ k=4) /\ n<=64*k /\
    Forall (Normal n) f /\ raw=readback 64 k (fill 64 k cpp clear 0 f) 0 (length f).
Theorem packed : forall n f raw, Pack n f raw -> Forall2 (W.encoded n) f raw.
Proof.
  intros n f raw [k [cpp [lanes [fit [norm ->]]]]].
  apply (reads 64 k n (Nat.neq_succ_0 63) fit cpp f clear 0 norm).
  intros s lt a i. unfold View,peek,clear. destruct (i <? 64*k); reflexivity.
Qed.
Theorem bounded : forall n f raw, Pack n f raw ->
  forall c, In c raw -> forall i, fst c i=true -> i<n.
Proof.
  intros n f raw [k [cpp [lanes [fit [norm ->]]]]].
  apply (in_range 64 k n (Nat.neq_succ_0 63) fit cpp f clear 0 norm).
  intros s lt a i. unfold View,peek,clear. destruct (i <? 64*k); reflexivity.
Qed.
Print Assumptions unique_slot.
Print Assumptions push_refines.
Print Assumptions accumulate.
Print Assumptions equivalent.
Print Assumptions earlier.
Print Assumptions reads.
Print Assumptions packed.
Print Assumptions bounded.
End PackingLink.

(* Finite-derivation simulation for the pre-optimization locklab wrappers.
   Each normal arc has a status-level operation. A compiler dump supplies
   the graph; Coq checks the proposed history invariant against every arc. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module ReturnLink.
Import ListNotations.
Module A := NegativeApi.
Inductive Integer := Minus (predecessor:nat) | Nonnegative (value:nat).
Definition classify z :=
  match z with Nonnegative 0 => A.CZero | Nonnegative 1 => A.COne | _ => A.CError end.
Inductive Op := Silent | Call | Branch (b:bool) | Write (v:nat) | Error | Copy.
Definition emit op : A.Trace :=
  match op with
  | Silent => [] | Call => [A.Invoke] | Branch b => [A.Check b]
  | Write v => [A.SetTemp (classify (Nonnegative v))]
  | Error => [A.SetError] | Copy => [A.Move]
  end.
Record Registers := Reg { status : option bool; temporary : option Integer;
                            result : option Integer }.
Definition empty := Reg None None None.
(* A branch with an unrelated condition has two possible silent edges.
   A branch that tests sat is constrained by the previous solve call. *)
Inductive Step (b:bool) : Registers -> Op -> Registers -> Prop :=
| Stutter : forall r, Step b r Silent r
| Solve : forall v tmp rc, Step b (Reg v tmp rc) Call (Reg (Some b) tmp rc)
| Test : forall v tmp rc, Step b (Reg (Some v) tmp rc) (Branch v) (Reg (Some v) tmp rc)
| Save : forall v tmp rc n, Step b (Reg v tmp rc) (Write n) (Reg v (Some (Nonnegative n)) rc)
| SetMinusOne : forall v tmp rc, Step b (Reg v tmp rc) Error (Reg v tmp (Some (Minus 0)))
| Assign : forall v tmp rc, Step b (Reg v tmp rc) Copy (Reg v tmp tmp).
Definition resume (b:bool) (r:Registers) (suffix:A.Trace) :=
  A.exec suffix b (status r) (option_map classify (temporary r)) (option_map classify (result r)).
Lemma step_simulates : forall b pre op post, Step b pre op post ->
  forall suffix, resume b pre (emit op ++ suffix) = resume b post suffix.
Proof.
  intros b pre op post H suffix. destruct H; try reflexivity.
  destruct v; reflexivity.
Qed.

Inductive PC :=
  L0 | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 |
  L10 | L11 | L12 | L13 | L14 | L15 | L16 | L17 | L18 | L19 |
  L20 | L21 | L22 | L23 | L24 | L25 | L26 | L27 | L28 | L29 |
  L30 | L31 | L32 | L33 | L34 | L35 | L36 | L37 | L38 | L39 |
  L40 | L41 | L42 | L43 | L44 | L45 | L46 | L47 | L48 | L49 |
  L50 | L51 | L52 | L53 | L54 | L55 | L56 | L57 | L58 | L59 |
  L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 | L69 |
  L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 |
  L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 |
  L90 | L91 | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 |
  L100 | L101 | L102 | L103 | L104 | L105 | L106 | L107 | L108 | L109 |
  L110 | L111 | L112 | L113 | L114 | L115 | L116 | L117 | L118 | L119 |
  L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 | L129 |
  L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 |
  L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 |
  L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 |
  L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 |
  L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 |
  L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 |
  L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 | L198 | L199 |
  L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 | L208 | L209 |
  L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 |
  L220 | L221 | L222 | L223 | L224 | L225 | L226 | L227 | L228 | L229 |
  L230 | L231 | L232 | L233 | L234 | L235 | L236 | L237 | L238 | L239 |
  L240 | L241 | L242 | L243 | L244 | L245 | L246 | L247 | L248 | L249 |
  L250 | L251 | L252 | L253 | L254 | L255 | L256 | L257 | L258 | L259.
Record Arc := Edge { src:PC; ins:Op; dst:PC }.
Record Graph := Program { entry:PC; handler:PC; edges:list Arc; returns:list PC }.
Definition Certificate := PC -> list A.Trace.
Record Decoder := Decode { allowed:list nat; if_true:A.Reply; if_false:A.Reply }.
Definition graphU := Program L0 L196
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L22; Edge L13 Silent L14; Edge L14 Silent L15;
   Edge L15 Silent L16; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L22; Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22;
   Edge L21 Silent L25; Edge L22 Silent L23; Edge L23 Error L24; Edge L25 Silent L26;
   Edge L26 Silent L27; Edge L27 Silent L28; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L88; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L51; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L71;
   Edge L61 Silent L62; Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65;
   Edge L65 Silent L71; Edge L65 Silent L66; Edge L66 Silent L67; Edge L67 Silent L68;
   Edge L67 Silent L74; Edge L68 Silent L69; Edge L69 Silent L70; Edge L70 Silent L71;
   Edge L70 Silent L74; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L76;
   Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77; Edge L77 Silent L78;
   Edge L78 Silent L79; Edge L78 Silent L82; Edge L79 Silent L80; Edge L80 Error L81;
   Edge L82 Silent L83; Edge L83 Silent L84; Edge L84 Silent L85; Edge L85 Silent L86;
   Edge L86 Silent L87; Edge L87 Silent L88; Edge L88 Silent L89; Edge L89 Silent L45;
   Edge L89 Silent L90; Edge L90 Silent L91; Edge L91 Silent L92; Edge L92 Call L93;
   Edge L93 (Branch true) L94; Edge L93 (Branch false) L106; Edge L94 Silent L95; Edge L95 Silent L96;
   Edge L96 Silent L97; Edge L97 Silent L103; Edge L97 Silent L98; Edge L98 Silent L99;
   Edge L99 Silent L100; Edge L100 Silent L101; Edge L101 Silent L102; Edge L102 Silent L103;
   Edge L102 Silent L106; Edge L103 Silent L104; Edge L104 Silent L105; Edge L105 Silent L108;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L110;
   Edge L110 Silent L111; Edge L110 Silent L114; Edge L111 Silent L112; Edge L112 Error L113;
   Edge L114 Silent L115; Edge L115 Silent L116; Edge L116 Silent L117; Edge L117 Silent L118;
   Edge L118 Silent L119; Edge L119 Silent L120; Edge L120 Silent L121; Edge L121 Silent L122;
   Edge L122 Silent L123; Edge L123 Silent L124; Edge L123 Silent L170; Edge L124 Silent L125;
   Edge L125 Silent L126; Edge L126 Silent L127; Edge L127 Silent L128; Edge L128 Silent L129;
   Edge L129 Silent L130; Edge L130 Silent L131; Edge L131 Silent L132; Edge L132 Silent L133;
   Edge L133 Silent L134; Edge L134 Silent L135; Edge L135 Silent L136; Edge L136 Silent L137;
   Edge L137 Silent L138; Edge L138 Silent L139; Edge L139 Silent L140; Edge L140 Silent L141;
   Edge L141 Silent L142; Edge L142 Silent L143; Edge L143 Silent L144; Edge L144 Silent L145;
   Edge L145 Silent L146; Edge L146 Silent L147; Edge L147 Silent L148; Edge L148 Silent L149;
   Edge L149 Silent L150; Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L156; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L161 Silent L162; Edge L162 Silent L163; Edge L163 Silent L164; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L171; Edge L170 Silent L171; Edge L171 Silent L172; Edge L172 Silent L173;
   Edge L173 (Branch true) L174; Edge L173 (Branch false) L177; Edge L174 Silent L175; Edge L175 (Write 1) L176;
   Edge L176 Silent L179; Edge L177 Silent L178; Edge L178 (Write 0) L179; Edge L179 Silent L180;
   Edge L180 Copy L181; Edge L182 Silent L183; Edge L183 Silent L184; Edge L184 Silent L185;
   Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188; Edge L188 Silent L189;
   Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192; Edge L192 Silent L193;
   Edge L193 Silent L194; Edge L194 Silent L195; Edge L195 Silent L196; Edge L196 Silent L197;
   Edge L197 Silent L198; Edge L198 Silent L199; Edge L199 Silent L200; Edge L200 Silent L201;
   Edge L201 Silent L202; Edge L202 Error L203; Edge L204 Silent L205; Edge L205 Silent L206;
   Edge L206 Silent L207; Edge L207 Silent L208; Edge L208 Silent L209; Edge L209 Silent L210;
   Edge L210 Silent L211]
  [L24; L81; L113; L181; L203].
Definition bagU0 : list A.Trace := [[]].
Definition bagU1 : list A.Trace := [[A.SetError]].
Definition bagU2 : list A.Trace := [[A.Invoke]].
Definition bagU3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagU4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagU5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagU6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagU7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagU8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagU9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagU10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagU11 : list A.Trace := [].
Definition certU : Certificate := fun i => match i with
 | L24 | L81 | L203 => bagU1
 | L93 => bagU2
 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 | L104 | L105 => bagU3
 | L106 | L107 | L108 | L109 | L110 | L111 | L112 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 => bagU4
 | L113 => bagU5
 | L174 | L175 => bagU6
 | L176 => bagU7
 | L177 | L178 => bagU8
 | L179 | L180 => bagU9
 | L181 => bagU10
 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L204 | L205 | L206 | L207 | L208 | L209 | L210 | L211 | L212 => bagU11
 | _ => bagU0 end.
Definition graphW := Program L0 L220
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L22; Edge L13 Silent L14; Edge L14 Silent L15;
   Edge L15 Silent L16; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L22; Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22;
   Edge L21 Silent L25; Edge L22 Silent L23; Edge L23 Error L24; Edge L25 Silent L26;
   Edge L26 Silent L27; Edge L27 Silent L28; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L108; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L51; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L62;
   Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65; Edge L65 Silent L66;
   Edge L66 Silent L67; Edge L67 Silent L68; Edge L68 Silent L69; Edge L69 Silent L70;
   Edge L70 Silent L71; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L74;
   Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77; Edge L77 Silent L78;
   Edge L78 Silent L79; Edge L79 Silent L80; Edge L80 Silent L81; Edge L81 Silent L91;
   Edge L81 Silent L82; Edge L82 Silent L83; Edge L83 Silent L84; Edge L84 Silent L85;
   Edge L85 Silent L91; Edge L85 Silent L86; Edge L86 Silent L87; Edge L87 Silent L88;
   Edge L87 Silent L94; Edge L88 Silent L89; Edge L89 Silent L90; Edge L90 Silent L91;
   Edge L90 Silent L94; Edge L91 Silent L92; Edge L92 Silent L93; Edge L93 Silent L96;
   Edge L94 Silent L95; Edge L95 Silent L96; Edge L96 Silent L97; Edge L97 Silent L98;
   Edge L98 Silent L99; Edge L98 Silent L102; Edge L99 Silent L100; Edge L100 Error L101;
   Edge L102 Silent L103; Edge L103 Silent L104; Edge L104 Silent L105; Edge L105 Silent L106;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L45;
   Edge L109 Silent L110; Edge L110 Silent L111; Edge L111 Silent L112; Edge L112 Call L113;
   Edge L113 (Branch true) L114; Edge L113 (Branch false) L126; Edge L114 Silent L115; Edge L115 Silent L116;
   Edge L116 Silent L117; Edge L117 Silent L123; Edge L117 Silent L118; Edge L118 Silent L119;
   Edge L119 Silent L120; Edge L120 Silent L121; Edge L121 Silent L122; Edge L122 Silent L123;
   Edge L122 Silent L126; Edge L123 Silent L124; Edge L124 Silent L125; Edge L125 Silent L128;
   Edge L126 Silent L127; Edge L127 Silent L128; Edge L128 Silent L129; Edge L129 Silent L130;
   Edge L130 Silent L131; Edge L130 Silent L134; Edge L131 Silent L132; Edge L132 Error L133;
   Edge L134 Silent L135; Edge L135 Silent L136; Edge L136 Silent L137; Edge L137 Silent L138;
   Edge L138 Silent L139; Edge L139 Silent L140; Edge L140 Silent L141; Edge L141 Silent L142;
   Edge L142 Silent L143; Edge L143 Silent L144; Edge L144 Silent L145; Edge L145 Silent L146;
   Edge L146 Silent L147; Edge L147 Silent L148; Edge L147 Silent L194; Edge L148 Silent L149;
   Edge L149 Silent L150; Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L156; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L161 Silent L162; Edge L162 Silent L163; Edge L163 Silent L164; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L170; Edge L170 Silent L171; Edge L171 Silent L172; Edge L172 Silent L173;
   Edge L173 Silent L174; Edge L174 Silent L175; Edge L175 Silent L176; Edge L176 Silent L177;
   Edge L177 Silent L178; Edge L178 Silent L179; Edge L179 Silent L180; Edge L180 Silent L181;
   Edge L181 Silent L182; Edge L182 Silent L183; Edge L183 Silent L184; Edge L184 Silent L185;
   Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188; Edge L188 Silent L189;
   Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192; Edge L192 Silent L193;
   Edge L193 Silent L195; Edge L194 Silent L195; Edge L195 Silent L196; Edge L196 Silent L197;
   Edge L197 (Branch true) L198; Edge L197 (Branch false) L201; Edge L198 Silent L199; Edge L199 (Write 1) L200;
   Edge L200 Silent L203; Edge L201 Silent L202; Edge L202 (Write 0) L203; Edge L203 Silent L204;
   Edge L204 Copy L205; Edge L206 Silent L207; Edge L207 Silent L208; Edge L208 Silent L209;
   Edge L209 Silent L210; Edge L210 Silent L211; Edge L211 Silent L212; Edge L212 Silent L213;
   Edge L213 Silent L214; Edge L214 Silent L215; Edge L215 Silent L216; Edge L216 Silent L217;
   Edge L217 Silent L218; Edge L218 Silent L219; Edge L219 Silent L220; Edge L220 Silent L221;
   Edge L221 Silent L222; Edge L222 Silent L223; Edge L223 Silent L224; Edge L224 Silent L225;
   Edge L225 Silent L226; Edge L226 Error L227; Edge L228 Silent L229; Edge L229 Silent L230;
   Edge L230 Silent L231; Edge L231 Silent L232; Edge L232 Silent L233; Edge L233 Silent L234;
   Edge L234 Silent L235]
  [L24; L101; L133; L205; L227].
Definition bagW0 : list A.Trace := [[]].
Definition bagW1 : list A.Trace := [[A.SetError]].
Definition bagW2 : list A.Trace := [[A.Invoke]].
Definition bagW3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagW4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagW5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagW6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagW7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagW8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagW9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagW10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagW11 : list A.Trace := [].
Definition certW : Certificate := fun i => match i with
 | L24 | L101 | L227 => bagW1
 | L113 => bagW2
 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 => bagW3
 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 => bagW4
 | L133 => bagW5
 | L198 | L199 => bagW6
 | L200 => bagW7
 | L201 | L202 => bagW8
 | L203 | L204 => bagW9
 | L205 => bagW10
 | L206 | L207 | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 | L228 | L229 | L230 | L231 | L232 | L233 | L234 | L235 | L236 => bagW11
 | _ => bagW0 end.
Definition graphN := Program L0 L243
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L14; Edge L14 Silent L15; Edge L15 Silent L16;
   Edge L16 Silent L25; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22; Edge L22 Silent L25;
   Edge L22 Silent L23; Edge L23 Silent L24; Edge L24 Silent L25; Edge L24 Silent L28;
   Edge L25 Silent L26; Edge L26 Error L27; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L45; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L118; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L62;
   Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65; Edge L65 Silent L66;
   Edge L66 Silent L67; Edge L67 Silent L68; Edge L68 Silent L69; Edge L69 Silent L70;
   Edge L70 Silent L71; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L85;
   Edge L73 Silent L74; Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77;
   Edge L77 Silent L78; Edge L78 Silent L85; Edge L78 Silent L79; Edge L79 Silent L80;
   Edge L80 Silent L81; Edge L81 Silent L82; Edge L81 Silent L88; Edge L82 Silent L83;
   Edge L83 Silent L84; Edge L84 Silent L85; Edge L84 Silent L88; Edge L85 Silent L86;
   Edge L86 Silent L87; Edge L87 Silent L90; Edge L88 Silent L89; Edge L89 Silent L90;
   Edge L90 Silent L91; Edge L91 Silent L92; Edge L92 Silent L93; Edge L93 Silent L94;
   Edge L94 Silent L95; Edge L95 Silent L96; Edge L96 Silent L97; Edge L97 Silent L98;
   Edge L98 Silent L99; Edge L99 Silent L100; Edge L100 Silent L101; Edge L101 Silent L102;
   Edge L102 Silent L103; Edge L102 Silent L106; Edge L103 Silent L104; Edge L104 Error L105;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L110;
   Edge L110 Silent L111; Edge L111 Silent L112; Edge L112 Silent L113; Edge L113 Silent L114;
   Edge L114 Silent L115; Edge L115 Silent L116; Edge L116 Silent L117; Edge L117 Silent L118;
   Edge L118 Silent L119; Edge L119 Silent L51; Edge L119 Silent L120; Edge L120 Silent L121;
   Edge L121 Silent L122; Edge L122 Silent L123; Edge L123 Call L124; Edge L124 Silent L125;
   Edge L125 Silent L126; Edge L126 Silent L127; Edge L126 Silent L130; Edge L127 Silent L128;
   Edge L128 Silent L129; Edge L129 Silent L132; Edge L130 Silent L131; Edge L131 Silent L132;
   Edge L132 Silent L133; Edge L133 Silent L134; Edge L134 Silent L135; Edge L135 Silent L136;
   Edge L136 Silent L137; Edge L137 Silent L138; Edge L138 Silent L139; Edge L139 Silent L140;
   Edge L140 Silent L141; Edge L141 Silent L142; Edge L142 Silent L143; Edge L143 Silent L144;
   Edge L144 (Branch true) L145; Edge L144 (Branch false) L156; Edge L145 Silent L146; Edge L146 Silent L147;
   Edge L147 Silent L148; Edge L148 Silent L153; Edge L148 Silent L149; Edge L149 Silent L150;
   Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153; Edge L152 Silent L156;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L158; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L160 Silent L164; Edge L161 Silent L162; Edge L162 Error L163; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L170; Edge L170 Silent L171; Edge L170 Silent L217; Edge L171 Silent L172;
   Edge L172 Silent L173; Edge L173 Silent L174; Edge L174 Silent L175; Edge L175 Silent L176;
   Edge L176 Silent L177; Edge L177 Silent L178; Edge L178 Silent L179; Edge L179 Silent L180;
   Edge L180 Silent L181; Edge L181 Silent L182; Edge L182 Silent L183; Edge L183 Silent L184;
   Edge L184 Silent L185; Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188;
   Edge L188 Silent L189; Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192;
   Edge L192 Silent L193; Edge L193 Silent L194; Edge L194 Silent L195; Edge L195 Silent L196;
   Edge L196 Silent L197; Edge L197 Silent L198; Edge L198 Silent L199; Edge L199 Silent L200;
   Edge L200 Silent L201; Edge L201 Silent L202; Edge L202 Silent L203; Edge L203 Silent L204;
   Edge L204 Silent L205; Edge L205 Silent L206; Edge L206 Silent L207; Edge L207 Silent L208;
   Edge L208 Silent L209; Edge L209 Silent L210; Edge L210 Silent L211; Edge L211 Silent L212;
   Edge L212 Silent L213; Edge L213 Silent L214; Edge L214 Silent L215; Edge L215 Silent L216;
   Edge L216 Silent L218; Edge L217 Silent L218; Edge L218 Silent L219; Edge L219 Silent L220;
   Edge L220 (Branch true) L221; Edge L220 (Branch false) L224; Edge L221 Silent L222; Edge L222 (Write 1) L223;
   Edge L223 Silent L226; Edge L224 Silent L225; Edge L225 (Write 0) L226; Edge L226 Silent L227;
   Edge L227 Copy L228; Edge L229 Silent L230; Edge L230 Silent L231; Edge L231 Silent L232;
   Edge L232 Silent L233; Edge L233 Silent L234; Edge L234 Silent L235; Edge L235 Silent L236;
   Edge L236 Silent L237; Edge L237 Silent L238; Edge L238 Silent L239; Edge L239 Silent L240;
   Edge L240 Silent L241; Edge L241 Silent L242; Edge L242 Silent L243; Edge L243 Silent L244;
   Edge L244 Silent L245; Edge L245 Silent L246; Edge L246 Silent L247; Edge L247 Silent L248;
   Edge L248 Silent L249; Edge L249 Error L250; Edge L251 Silent L252; Edge L252 Silent L253;
   Edge L253 Silent L254; Edge L254 Silent L255; Edge L255 Silent L256; Edge L256 Silent L257;
   Edge L257 Silent L258]
  [L27; L105; L163; L228; L250].
Definition bagN0 : list A.Trace := [[]].
Definition bagN1 : list A.Trace := [[A.SetError]].
Definition bagN2 : list A.Trace := [[A.Invoke]].
Definition bagN3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagN4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagN5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagN6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagN7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagN8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagN9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagN10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagN11 : list A.Trace := [].
Definition certN : Certificate := fun i => match i with
 | L27 | L105 | L250 => bagN1
 | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 => bagN2
 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 => bagN3
 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 | L220 => bagN4
 | L163 => bagN5
 | L221 | L222 => bagN6
 | L223 => bagN7
 | L224 | L225 => bagN8
 | L226 | L227 => bagN9
 | L228 => bagN10
 | L229 | L230 | L231 | L232 | L233 | L234 | L235 | L236 | L237 | L238 | L239 | L240 | L241 | L242 | L251 | L252 | L253 | L254 | L255 | L256 | L257 | L258 | L259 => bagN11
 | _ => bagN0 end.
Definition code (w:A.Build) := match w with
  | A.Unified64 => graphU | A.Unified128 => graphW
  | A.NativeFast | A.NativeAdapter => graphN end.
Definition certificate (w:A.Build) := match w with
  | A.Unified64 => certU | A.Unified128 => certW
  | A.NativeFast | A.NativeAdapter => certN end.
Definition decoder (w:A.Build) := match w with
  | A.Unified64 => Decode [0; 1] A.SAT A.UNSAT
  | A.Unified128 => Decode [0; 1] A.SAT A.UNSAT
  | A.NativeFast => Decode [0; 1] A.SAT A.UNSAT
  | A.NativeAdapter => Decode [0; 1] A.SAT A.UNSAT
  end.

(* The two forms represent all integer results, including errors outside
   the wrapper's three ordinary values. Minus k denotes -(k+1). *)
Definition python (w:A.Build) (z:Integer) :=
  let d:=decoder w in
  match z with
  | Minus _ => A.Raised
  | Nonnegative n =>
    if existsb (Nat.eqb n) (allowed d) then
       if Nat.eqb n 0 then if_false d else if_true d
    else A.Raised
  end.
Lemma python_agrees : forall w z, python w z = A.decode w (classify z).
Proof. intros w z. destruct w; destruct z as [n|[|[|n]]]; reflexivity. Qed.

Definition same_event (x y:A.Event) : {x=y}+{x<>y}.
Proof. decide equality; decide equality. Defined.
Definition member (p:A.Trace) (ps:list A.Trace) :=
  if in_dec (list_eq_dec same_event) p ps then true else false.
Lemma member_in : forall p ps, member p ps = true -> In p ps.
Proof. intros p ps. unfold member. destruct (in_dec _ _ _); auto. discriminate. Qed.
Definition at_pc (w:A.Build) (i:PC) := certificate w i.
Definition edge_closed w (e:Arc) :=
  forallb (fun p => member (p ++ emit (ins e)) (at_pc w (dst e))) (at_pc w (src e)).
Definition final_closed w i :=
  forallb (fun p => member (p ++ [A.Finish]) (A.paths w)) (at_pc w i).
Definition verified w :=
  let g:=code w in
     member [] (at_pc w (entry g)) &&
    (member [] (at_pc w (handler g)) &&
    (forallb (edge_closed w) (edges g) && forallb (final_closed w) (returns g))).
Theorem certificate_checked : forall w, verified w = true.
Proof. intros []; reflexivity. Qed.

(* Explicit small steps with no depth or history bound. The catch-only
   entry starts with no status because it overwrites the result with -1. *)
Inductive Reach (w:A.Build) (b:bool) : PC -> Registers -> Prop :=
| Begin : Reach w b (entry (code w)) empty
| Caught : Reach w b (handler (code w)) empty
| Take : forall e before after, In e (edges (code w)) ->
    Reach w b (src e) before -> Step b before (ins e) after ->
    Reach w b (dst e) after.
Theorem any_prefix : forall w b i r, Reach w b i r ->
  exists p, In p (at_pc w i) /\
    forall rest, A.run (p++rest) b = resume b r rest.
Proof.
  intros w b i r path. pose proof (certificate_checked w) as checked.
  unfold verified in checked. repeat rewrite andb_true_iff in checked.
  destruct checked as [start [catch [arcs exits]]].
  induction path as [| |e before after present path ih delta].
  - exists []. split. exact (member_in _ _ start). intro rest. reflexivity.
  - exists []. split. exact (member_in _ _ catch). intro rest. reflexivity.
  - destruct ih as [p [allowedHere agrees]].
    pose proof (proj1 (forallb_forall _ _) arcs e present) as valid.
    unfold edge_closed in valid.
    exists (p++emit (ins e)). split.
    + exact (member_in _ _ (proj1 (forallb_forall _ _) valid p allowedHere)).
    + intro rest. rewrite <- app_assoc, agrees. exact (step_simulates _ _ _ _ delta rest).
Qed.
Inductive Public (w:A.Build) : option bool -> A.Reply -> Prop :=
| Returned : forall b i r z, Reach w b i r ->
    In i (returns (code w)) -> result r = Some z ->
    Public w (status r) (python w z).
Theorem public_trace : forall w seen answer, Public w seen answer ->
  exists t b z, In t (A.paths w) /\ A.run t b = Some (seen,z) /\ A.decode w z = answer.
Proof.
  intros w seen answer hr. destruct hr as [b i r z path final eq].
  destruct (any_prefix _ _ _ _ path) as [p [history agrees]].
  pose proof (certificate_checked w) as checked.
  unfold verified in checked. repeat rewrite andb_true_iff in checked.
  destruct checked as [_ [_ [_ exits]]].
  pose proof (proj1 (forallb_forall _ _) exits i final) as ok.
  unfold final_closed in ok.
  exists (p++[A.Finish]),b,(classify z). split.
  - exact (member_in _ _ (proj1 (forallb_forall _ _) ok p history)).
  - split.
    + rewrite agrees. unfold resume. rewrite eq. reflexivity.
    + symmetry. exact (python_agrees w z).
Qed.
Theorem public_unsat : forall w seen, Public w seen A.UNSAT -> seen = Some false.
Proof.
  intros w seen p. destruct (public_trace _ _ _ p) as [t [b [z [i [run ans]]]]].
  exact (proj2 (A.unsat_origin _ _ _ _ _ i run ans)).
Qed.
Print Assumptions step_simulates.
Print Assumptions python_agrees.
Print Assumptions certificate_checked.
Print Assumptions any_prefix.
Print Assumptions public_trace.
Print Assumptions public_unsat.
End ReturnLink.

(* Projected machine for the exact reduce callback in the pinned builds.
   A missing outer result means that a chosen loop clock did not suffice.
   Its only inner negative result comes from a nonzero reduced RHS with
   zero coefficients. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Module ReduceLink.
Import ExtendProof.
Module D := NegativeReduce.
Definition Bounded n (a:Word) := forall i, a i=true -> i<n.
Definition Same (a b:Word) := forall i, a i=b i.
Definition landw (a b:Word) : Word := fun i => andb (a i) (b i).
Definition minus (a b:Word) : Word := fun i => andb (a i) (negb (b i)).
Definition mark (a:Word) i b := D.Put a i (orb (a i) b).
Fixpoint index (top:bool) (n:nat) (a:Word) : option nat :=
  match n with
  | 0 => None
  | S k => match index top k a with
    | None => if a k then Some k else None
    | Some j => if andb top (a k) then Some k else Some j
    end
  end.
Definition high := index true.
Definition low := index false.
Definition empty n (x:Word) := match high n x with None => true | _ => false end.
Lemma index_spec : forall top n a,
  match index top n a with
  | None => forall j, j<n -> a j=false
  | Some i => i<n /\ a i=true /\ forall j, j<n -> a j=true ->
        if top then j<=i else i<=j
  end.
Proof.
  intros top n a. induction n as [|k ih].
  - intros j h. destruct (Nat.nlt_0_r j h).
  - simpl. destruct (index top k a) as [i|] eqn:q.
    + destruct ih as [lt [hi ord]]. destruct top.
      * simpl. destruct (a k) eqn:h.
        -- split. apply Nat.lt_succ_diag_r. split. exact h.
           intros j ltj _. exact (proj1 (Nat.lt_succ_r _ _) ltj).
        -- split. exact (Nat.lt_lt_succ_r _ _ lt). split. exact hi.
           intros j ltj hj. apply ord.
           ++ destruct (proj1 (Nat.lt_eq_cases _ _) (proj1 (Nat.lt_succ_r _ _) ltj))
                 as [l|e]. exact l. subst j. rewrite h in hj. discriminate.
           ++ exact hj.
      * simpl. split. exact (Nat.lt_lt_succ_r _ _ lt). split. exact hi.
        intros j ltj hj. destruct (proj1 (Nat.lt_eq_cases _ _) (proj1 (Nat.lt_succ_r _ _) ltj))
           as [l|e]. exact (ord j l hj). subst j. exact (Nat.lt_le_incl _ _ lt).
    + destruct (a k) eqn:h.
      * split. apply Nat.lt_succ_diag_r. split. exact h.
        intros j ltj hj. destruct (proj1 (Nat.lt_eq_cases _ _) (proj1 (Nat.lt_succ_r _ _) ltj))
           as [l|e]. rewrite (ih j l) in hj. discriminate.
        subst j. destruct top; apply Nat.le_refl.
      * intros j ltj. destruct (proj1 (Nat.lt_eq_cases _ _) (proj1 (Nat.lt_succ_r _ _) ltj))
           as [l|e]. exact (ih j l). subst j. exact h.
Qed.
Lemma no_index : forall n x top, Bounded n x -> index top n x=None -> D.Zeros x.
Proof.
  intros n x top b z i. pose proof (index_spec top n x) as h. rewrite z in h.
  destruct (x i) eqn:e. rewrite (h i (b i e)) in e. discriminate. reflexivity.
Qed.
Lemma top_at : forall n x i, Bounded n x -> high n x=Some i -> D.High n i x.
Proof.
  intros n x i b h. pose proof (index_spec true n x) as p.
  unfold high in h. rewrite h in p. destruct p as [lt [bit ord]].
  split. exact lt. split. exact bit. intros j e. exact (ord j (b j e) e).
Qed.
Lemma low_at : forall n x i, low n x=Some i -> D.Low i x.
Proof.
  intros n x i h. pose proof (index_spec false n x) as p.
  unfold low in h. rewrite h in p. destruct p as [lt [bit ord]].
  split. exact bit. intros j e.
  destruct (Nat.lt_ge_cases j n) as [l|ge].
  exact (ord j l e). exact (Nat.le_trans _ _ _ (Nat.lt_le_incl _ _ lt) ge).
Qed.
Lemma empty_is_zero : forall n x, Bounded n x -> (empty n x=true <-> D.Zeros x).
Proof.
  intros n x b. unfold empty. destruct (high n x) as [i|] eqn:h.
  - split. discriminate. intro z. destruct (top_at _ _ _ b h) as [_ [bit _]].
    rewrite (z i) in bit. discriminate.
  - split. intros _. exact (no_index _ _ true b h). intro h'. reflexivity.
Qed.
Lemma sum_bound : forall n a b, Bounded n a -> Bounded n b -> Bounded n (Sum a b).
Proof.
  intros n a b x y i. unfold Sum. destruct (a i) eqn:l.
  - intro e. exact (x i l).
  - destruct (b i) eqn:r. intro e. exact (y i r). discriminate.
Qed.
Lemma drop_bound : forall n m i, Bounded n m -> m i=true -> Bounded n (D.drop m i).
Proof.
  intros n m i bound set. apply sum_bound. exact bound.
  intros j hit. unfold D.bit in hit. destruct (Nat.eq_dec j i) as [->|ne].
  exact (bound i set). rewrite D.other in hit by exact ne. discriminate.
Qed.

(* Physical rows, RHS and pivot bits occupy separate stores. *)
Record Reg := Mk { rows : nat -> Word; rhs : Word; pivots : Word }.
Definition reset := Mk (fun _ => D.Zero) D.Zero D.Zero.
Definition save (r:Reg) i m b :=
  Mk (D.Put (rows r) i m) (mark (rhs r) i b) (mark (pivots r) i true).
Definition Represents (n:nat) (r:Reg) (t:D.Table) :=
  forall j, match t j with
   | None => D.Zeros (rows r j) /\ rhs r j=false /\ pivots r j=false
   | Some (m,b) => rows r j=m /\ rhs r j=b /\ pivots r j=true /\ D.High n j m
   end.
Lemma reset_ok : forall n, Represents n reset (fun _=>None).
Proof. intros n j. split. intro i. reflexivity. split; reflexivity. Qed.
Lemma high_bound : forall n i m, D.High n i m -> Bounded n m.
Proof.
  intros n i m [bound [_ order]] j h.
  exact (Nat.le_lt_trans _ _ _ (order j h) bound).
Qed.
Lemma mark_ok : forall n r t i m b,
  Represents n r t -> D.High n i m -> t i=None ->
  Represents n (save r i m b) (D.Put t i (Some (m,b))).
Proof.
  intros n r t i m b ok top unused j. destruct (Nat.eq_dec j i) as [->|ne].
  - pose proof (ok i) as z. rewrite unused in z. destruct z as [_ [R P]].
    rewrite D.same. simpl. unfold mark. rewrite !D.same, R, P.
    split. reflexivity. split. reflexivity. split. reflexivity. exact top.
  - specialize (ok j). rewrite D.other by exact ne. simpl. unfold mark.
    rewrite !D.other by exact ne. exact ok.
Qed.
Definition Correspond (n:nat) (o:option Reg) (u:option D.Table) :=
  match o,u with
    | None,None => True
    | Some r,Some t => Represents n r t
    | _,_ => False
  end.
Fixpoint insert (n fuel:nat) (r:Reg) (m:Word) (b:bool) : option (option Reg) :=
  match high n m with
  | None => Some (if b then None else Some r)
  | Some i =>
    if empty n (rows r i) then Some (Some (save r i m b))
    else match fuel with
    | 0 => None
    | S k => insert n k r (Sum m (rows r i)) (xorb b (rhs r i))
    end
  end.
Lemma high_nonzero : forall n i m, D.High n i m -> empty n m=false.
Proof.
  intros n i m h. destruct (empty n m) eqn:e.
  - pose proof (proj1 (empty_is_zero n m (high_bound _ _ _ h)) e i) as z.
    rewrite (proj1 (proj2 h)) in z. discriminate.
  - reflexivity.
Qed.
Lemma insert_trace : forall n fuel r t, Represents n r t ->
  forall m b out, Bounded n m -> insert n fuel r m b=Some out ->
  exists u, D.Insert n t m b u /\ Correspond n out u.
Proof.
  intros n fuel r t inv. induction fuel as [|k ih]; intros m b out width call;
    simpl in call; destruct (high n m) as [i|] eqn:ind.
  - pose proof (top_at _ _ _ width ind) as H. pose proof (inv i) as slot.
    destruct (t i) as [[a c]|] eqn:ti.
    + destruct slot as [a' [_ [_ h]]]. rewrite a',(high_nonzero _ _ _ h) in call.
      discriminate.
    + destruct slot as [z _]. assert (B : Bounded n (rows r i)).
      { intros j v. rewrite z in v. discriminate. }
      rewrite (proj2 (empty_is_zero _ _ B) z) in call.
      inversion call. subst out.
      exists (Some (D.Put t i (Some (m,b)))). split.
      exact (D.Save n t m b i H ti). exact (mark_ok _ _ _ _ _ _ inv H ti).
  - pose proof (no_index _ _ true width ind) as z. destruct b; inversion call; subst out.
    + exists None. split. exact (D.Inconsistent _ _ _ z). exact I.
    + exists (Some t). split. exact (D.Redundant _ _ _ z). exact inv.
  - pose proof (top_at _ _ _ width ind) as H. pose proof (inv i) as slot.
    destruct (t i) as [[a c]|] eqn:ti.
    + destruct slot as [a' [c' [_ h]]].
      rewrite a',c',(high_nonzero _ _ _ h) in call.
      destruct (ih _ _ _ (sum_bound _ _ _ width (high_bound _ _ _ h)) call)
        as [u [step rel]]. exists u. split.
      exact (D.Eliminate n t m b i a c u H ti step). exact rel.
    + destruct slot as [z _]. assert (B : Bounded n (rows r i)).
      { intros j v. rewrite z in v. discriminate. }
      rewrite (proj2 (empty_is_zero _ _ B) z) in call.
      inversion call. subst out.
      exists (Some (D.Put t i (Some (m,b)))). split.
      exact (D.Save n t m b i H ti). exact (mark_ok _ _ _ _ _ _ inv H ti).
  - pose proof (no_index _ _ true width ind) as z. destruct b; inversion call; subst out.
    + exists None. split. exact (D.Inconsistent _ _ _ z). exact I.
    + exists (Some t). split. exact (D.Redundant _ _ _ z). exact inv.
Qed.

Fixpoint parity (n:nat) (a:Word) : bool :=
  match n with 0 => false | S k => xorb (parity k a) (a k) end.
Lemma parity_dot : forall n a x, parity n (landw a x)=Dot n a x.
Proof. induction n as [|n ih]; intros a x. reflexivity.
  simpl. rewrite ih. reflexivity. Qed.
Fixpoint build n fuel s (eq:list D.Eqn) (r:Reg) : option (option Reg) :=
  match eq with
  | nil => Some (Some r)
  | (a,b)::tail =>
      match insert n fuel r (Remaining s a) (xorb b (parity n (landw a (Stored s)))) with
      | None => None
      | Some None => Some None
      | Some (Some r') => build n fuel s tail r'
      end
  end.
Definition Input n eq := Forall (fun e:D.Eqn => Bounded n (fst e)) eq.
Lemma build_trace : forall n fuel s eq, Input n eq ->
  forall r t out, Represents n r t -> build n fuel s eq r=Some out ->
  exists u, D.Build n s eq t u /\ Correspond n out u.
Proof.
  intros n fuel s eq inside. induction inside as [|[a b] tail w rest ih];
    intros r t out inv call.
  - simpl in call. inversion call. subst out. exists (Some t). split. constructor. exact inv.
  - simpl in call. rewrite parity_dot in call.
    assert (bound : Bounded n (Remaining s a)).
    { intros i h. unfold Remaining in h. destruct (s i). discriminate. exact (w i h). }
    destruct (insert n fuel r (Remaining s a) (xorb b (Dot n a (Stored s)))) as [o|] eqn:h.
    + destruct (insert_trace _ _ _ _ inv _ _ _ bound h) as [u [tr ok]].
      destruct o as [r'|]; destruct u as [t'|]; simpl in ok; try contradiction.
      * destruct (ih _ _ _ ok call) as [v [tree rel]]. exists v. split.
        exact (D.Continue _ _ _ _ _ _ _ _ tr tree). exact rel.
      * inversion call. subst out. exists None. split. exact (D.Clash _ _ _ _ _ _ tr). exact I.
    + discriminate.
Qed.
Lemma mark_correspond : forall n r t, Represents n r t -> Same (pivots r) (D.pivot t).
Proof.
  intros n r t reg i. specialize (reg i). unfold D.pivot. destruct (t i) as [[m b]|].
  exact (proj1 (proj2 (proj2 reg))). exact (proj2 (proj2 reg)).
Qed.
Lemma marks_bound : forall n r t, Represents n r t -> Bounded n (pivots r).
Proof.
  intros n r t reg i set. specialize (reg i). destruct (t i) as [[m b]|].
  exact (proj1 (proj2 (proj2 (proj2 reg)))).
  rewrite (proj2 (proj2 reg)) in set. discriminate.
Qed.
Definition CoeffOK n (c c':D.Coeff) :=
  forall i, Bounded n (c i) /\ Same (c i) (c' i).
Lemma same_low : forall a b i, Same a b -> D.Low i a -> D.Low i b.
Proof.
  intros a b i h [hit lo]. split. rewrite <- h. exact hit.
  intros j p. apply lo. rewrite h. exact p.
Qed.
Lemma same_xor : forall a b u v, Same a b -> Same u v -> Same (Sum a u) (Sum b v).
Proof. intros a b u v f g i. unfold Sum. rewrite f,g. reflexivity. Qed.
Fixpoint fold n (fuel:nat) (c:D.Coeff) (p d:Word) : option Word :=
  match low n p with
  | None => Some d
  | Some i => match fuel with
    | 0 => None
    | S k => fold n k c (D.drop p i) (Sum d (c i))
    end
  end.
Lemma fold_trace : forall n fuel c c', CoeffOK n c c' ->
  forall p p' d d' out, Same p p' -> Same d d' ->
  Bounded n p -> Bounded n d -> fold n fuel c p d=Some out ->
  exists o', D.Fold c' p' d' o' /\ Bounded n out /\ Same out o'.
Proof.
  intros n fuel c c' table. induction fuel as [|k ih]; intros p p' d d' out hp hd wp wd f;
    simpl in f; destruct (low n p) as [i|] eqn:h.
  - discriminate.
  - inversion f. subst out. exists d'. split.
    + constructor. intro j. rewrite <- hp. exact (no_index _ _ false wp h j).
    + exact (conj wd hd).
  - pose proof (low_at _ _ _ h) as lo. destruct (table i) as [wi hi].
    assert (next : Same (D.drop p i) (D.drop p' i)).
    { apply same_xor. exact hp. intro j. reflexivity. }
    destruct (ih _ _ _ _ _ next (same_xor _ _ _ _ hd hi)
      (drop_bound _ _ _ wp (proj1 lo)) (sum_bound _ _ _ wd wi) f)
      as [z [tr ok]].
    exists z. split. exact (D.FoldStep c' p' d' i z (same_low _ _ _ hp lo) tr). exact ok.
  - inversion f. subst out. exists d'. split.
    + constructor. intro j. rewrite <- hp. exact (no_index _ _ false wp h j).
    + exact (conj wd hd).
Qed.
Lemma slots : forall n r t i, Represents n r t -> pivots r i=true ->
  t i=Some (rows r i,rhs r i) /\ D.High n i (rows r i).
Proof.
  intros n r t i inv set. specialize (inv i). destruct (t i) as [[m b]|].
  - destruct inv as [row [val [_ bound]]]. rewrite row,val. split; [reflexivity|exact bound].
  - rewrite (proj2 (proj2 inv)) in set. discriminate.
Qed.
Lemma coeff_put : forall n c c' i d d', CoeffOK n c c' -> Bounded n d ->
  Same d d' -> CoeffOK n (D.Put c i d) (D.Put c' i d').
Proof.
  intros n c c' i d d' ok w h j. destruct (Nat.eq_dec j i) as [->|ne].
  rewrite !D.same. exact (conj w h).
  rewrite !D.other by exact ne. exact (ok j).
Qed.
Definition Subset (a b:Word) := forall i, a i=true -> b i=true.
Lemma remove_subset : forall l p i, Subset l p -> l i=true -> Subset (D.drop l i) p.
Proof.
  intros l p i incl hit j e. apply incl. unfold D.drop,Sum,D.bit in e.
  destruct (Nat.eq_dec j i) as [->|ne]. exact hit.
  rewrite D.other in e by exact ne. destruct (l j); [reflexivity|discriminate].
Qed.
Lemma start_fold : forall n r t c c' m fuel d, Represents n r t -> CoeffOK n c c' ->
  Bounded n m ->
  fold n fuel c (landw m (pivots r)) (minus m (pivots r))=Some d ->
  exists d', D.Fold c' (D.sub t m) (D.initial t m) d' /\
      Bounded n d /\ Same d d'.
Proof.
  intros n r t c c' m fuel d inv ok w run.
  pose proof (mark_correspond _ _ _ inv) as p.
  refine (fold_trace n fuel c c' ok _ _ _ _ _ _ _ _ _ run).
  - intro j. unfold landw,D.sub. rewrite p. reflexivity.
  - intro j. unfold minus,D.initial,Sum,D.sub. rewrite p.
    destruct (m j),(D.pivot t j); reflexivity.
  - intros j e. unfold landw in e. apply andb_true_iff in e. exact (w j (proj1 e)).
  - intros j e. unfold minus in e. apply andb_true_iff in e. exact (w j (proj1 e)).
Qed.

Fixpoint sweep (n budget fuel:nat) (r:Reg) (left:Word) (c:D.Coeff)
    (v u:Word) : option State :=
  match low n left with
  | None => Some (D.output u v)
  | Some i => match fuel with
    | 0 => None
    | S k =>
       let rest := D.drop (rows r i) i in
       match fold n budget c (landw rest (pivots r)) (minus rest (pivots r)) with
       | None => None
       | Some d =>
         let w := xorb (rhs r i) (parity n (landw rest v)) in
         sweep n budget k r (D.drop left i) (D.Put c i d)
            (mark v i w) (mark u i (empty n d))
       end
    end
  end.
Lemma sweep_trace : forall n budget fuel r t, Represents n r t ->
  forall l l' c c' v u result, Same l l' -> Subset l (pivots r) -> CoeffOK n c c' ->
    sweep n budget fuel r l c v u=Some result -> D.Sweep n t l' c' v u result.
Proof.
  intros n budget fuel r t reg. induction fuel as [|k ih]; intros l l' c c' v u result h sub ok run;
    assert (wd:Bounded n l) by (intros j e; exact (marks_bound _ _ _ reg j (sub j e)));
    simpl in run; destruct (low n l) as [i|] eqn:idx.
  - discriminate.
  - inversion run. subst result. constructor. intro j. rewrite <- h. exact (no_index _ _ false wd idx j).
  - pose proof (low_at _ _ _ idx) as lo.
    destruct (slots _ _ _ i reg (sub i (proj1 lo))) as [read hi].
    pose proof (drop_bound _ _ i (high_bound _ _ _ hi) (proj1 (proj2 hi))) as bound.
    destruct (fold n budget c (landw (D.drop (rows r i) i) (pivots r))
      (minus (D.drop (rows r i) i) (pivots r))) as [d|] eqn:fd.
    + destruct (start_fold _ _ _ _ _ _ _ _ reg ok bound fd) as [d' [tr [w same]]].
      refine (D.Process n t l' c' v u i (rows r i) (rhs r i) d' (empty n d) result
        (same_low _ _ _ h lo) read tr _ _).
      * rewrite (empty_is_zero _ _ w). split.
        -- intros z j. rewrite <- same. exact (z j).
        -- intros z j. rewrite same. exact (z j).
      * rewrite parity_dot in run.
        refine (ih _ _ _ _ _ _ _ _ (remove_subset _ _ i sub (proj1 lo))
            (coeff_put _ _ _ i _ _ ok w same) run).
        apply same_xor. exact h. intro j. reflexivity.
    + discriminate.
  - inversion run. subst result. constructor. intro j. rewrite <- h. exact (no_index _ _ false wd idx j).
Qed.

Definition reduce (n fuel:nat) (s:State) (eq:list D.Eqn) : option (option State) :=
  match build n fuel s eq reset with
  | None => None
  | Some None => Some None
  | Some (Some r) =>
    match sweep n fuel fuel r (pivots r) (fun _ => D.Zero) (Stored s) D.Zero with
       | None => None
       | Some fixed => Some (Some fixed)
    end
  end.
Definition Exec (n:nat) (s:State) (eq:list D.Eqn) (out:option State) :=
  Input n eq /\ exists fuel, reduce n fuel s eq=Some out.
Theorem refines : forall n s eq out, Exec n s eq out -> D.Run n s eq out.
Proof.
  intros n s eq out [w [fuel h]]. unfold reduce in h.
  destruct (build n fuel s eq reset) as [o|] eqn:b.
  - destruct (build_trace n fuel s eq w reset _ _ (reset_ok n) b) as [u [built ok]].
    destruct o as [r|]; destruct u as [t|]; simpl in ok; try contradiction.
    + destruct (sweep n fuel fuel r (pivots r) (fun _ => D.Zero) (Stored s) D.Zero)
         as [fixed|] eqn:p.
      * inversion h. subst out. refine (D.ReturnUnits n s eq t fixed built _).
        refine (sweep_trace n fuel fuel r t ok _ _ _ _ _ _ _ (mark_correspond _ _ _ ok) _ _ p).
        -- intros i set. exact set.
        -- intro i. split. intros j bad. discriminate. intro j. reflexivity.
      * discriminate.
    + inversion h. subst out. exact (D.Reject n s eq built).
  - discriminate.
Qed.

(* A physical-width loop clock suffices for every represented input.
   The concrete program has no clock. This is an interpreter bound only. *)
Lemma insert_returns : forall n fuel r t, Represents n r t ->
  forall m b, Bounded n m -> Bounded fuel m ->
  exists out, insert n fuel r m b=Some out.
Proof.
  intros n fuel r t inv. induction fuel as [|k ih]; intros m b physical w;
    simpl; destruct (high n m) as [i|] eqn:h.
  - destruct (top_at _ _ _ physical h) as [_ [mset _]].
    destruct (Nat.nlt_0_r i (w i mset)).
  - eexists. reflexivity.
  - destruct (empty n (rows r i)) eqn:z.
    + eexists. reflexivity.
    + pose proof (inv i) as slot. destruct (t i) as [[a rhsval]|].
      * destruct slot as [v [_ [_ hi]]]. rewrite v. apply ih.
        -- exact (sum_bound _ _ _ physical (high_bound _ _ _ hi)).
        -- destruct (top_at _ _ _ physical h) as [_ [set1 before1]].
           destruct hi as [_ [set2 before2]].
           intros j hit. unfold Sum in hit.
           assert (le : j<=i).
           { destruct (m j) eqn:mj. exact (before1 j mj).
             destruct (a j) eqn:aj. exact (before2 j aj). discriminate. }
           assert (strict : j<i).
           { destruct (proj1 (Nat.lt_eq_cases _ _) le) as [lt|e]. exact lt.
             subst j. rewrite set1,set2 in hit. discriminate. }
           exact (Nat.lt_le_trans _ _ _ strict (proj1 (Nat.lt_succ_r _ _) (w i set1))).
      * destruct slot as [blank _]. assert (bound : Bounded n (rows r i)).
        { intros j e. rewrite blank in e. discriminate. }
        rewrite (proj2 (empty_is_zero _ _ bound) blank) in z. discriminate.
  - eexists. reflexivity.
Qed.
Lemma build_returns : forall n s eq, Input n eq -> forall r t, Represents n r t ->
   exists out, build n n s eq r=Some out.
Proof.
  intros n s eq inside. induction inside as [|[a b] tail w rest ih]; intros r t inv.
  - eexists. reflexivity.
  - simpl. assert (wm : Bounded n (Remaining s a)).
    { intros i h. unfold Remaining in h. destruct (s i). discriminate. exact (w i h). }
    destruct (insert_returns n n r t inv _ (xorb b (parity n (landw a (Stored s)))) wm wm)
      as [out e]. rewrite e.
    destruct (insert_trace _ _ _ _ inv _ _ _ wm e) as [u [_ ok]].
    destruct out as [r'|]. destruct u as [t'|].
    + exact (ih _ _ ok).
    + inversion ok.
    + eexists. reflexivity.
Qed.
Definition Enough n fuel (m:Word) := forall j, m j=true -> n<=j+fuel.
Lemma enough_init : forall n m, Enough n n m.
Proof. intros n m i _. apply Nat.le_add_l. Qed.
Lemma low_lt : forall n m i, low n m=Some i -> i<n.
Proof.
  intros n m i h. pose proof (index_spec false n m) as p.
  unfold low in h. rewrite h in p. exact (proj1 p).
Qed.
Lemma at_end : forall n m i, low n m=Some i -> Enough n 0 m -> False.
Proof.
  intros n m i h e. specialize (e i (proj1 (low_at _ _ _ h))).
  rewrite Nat.add_0_r in e. exact (Nat.lt_irrefl i (Nat.lt_le_trans _ _ _ (low_lt _ _ _ h) e)).
Qed.
Lemma advance : forall n k m i, low n m=Some i -> Enough n (S k) m ->
  Enough n k (D.drop m i).
Proof.
  intros n k m i h e j hit. destruct (low_at _ _ _ h) as [set least].
  unfold D.drop,Sum,D.bit in hit. destruct (Nat.eq_dec j i) as [->|ne].
  - rewrite D.same,set in hit. discriminate.
  - rewrite D.other in hit by exact ne. destruct (m j) eqn:bit.
    + destruct (proj1 (Nat.lt_eq_cases _ _) (least j bit)) as [lt|bad].
      * specialize (e i set). rewrite Nat.add_succ_r in e.
        refine (Nat.le_trans _ _ _ e _). change (S i+k<=j+k). apply Nat.add_le_mono_r. exact lt.
      * symmetry in bad. contradiction.
    + discriminate.
Qed.
Lemma fold_returns : forall n fuel c p d, Enough n fuel p ->
  exists out, fold n fuel c p d=Some out.
Proof.
  intros n fuel. induction fuel as [|k ih]; intros c p d hp; simpl;
    destruct (low n p) as [i|] eqn:h.
  - destruct (at_end _ _ _ h hp).
  - eexists. reflexivity.
  - apply ih. exact (advance _ _ _ _ h hp).
  - eexists. reflexivity.
Qed.
Lemma sweep_returns : forall n fuel r l c v u, Enough n fuel l ->
  exists out, sweep n n fuel r l c v u=Some out.
Proof.
  intros n fuel. induction fuel as [|k ih]; intros r l c v u hp; simpl;
    destruct (low n l) as [i|] eqn:h.
  - destruct (at_end _ _ _ h hp).
  - eexists. reflexivity.
  - destruct (fold_returns n n c (landw (D.drop (rows r i) i) (pivots r))
      (minus (D.drop (rows r i) i) (pivots r)) (enough_init _ _)) as [d fd].
    rewrite fd. apply ih. exact (advance _ _ _ _ h hp).
  - eexists. reflexivity.
Qed.
Theorem complete : forall n s eq, Input n eq ->
  exists out, reduce n n s eq=Some out /\ D.Run n s eq out.
Proof.
  intros n s eq h.
  assert (done : exists out, reduce n n s eq=Some out).
  { unfold reduce. destruct (build_returns n s eq h _ _ (reset_ok n)) as [[r|] tr]; rewrite tr.
    - destruct (sweep_returns n n r (pivots r) (fun _ => D.Zero) (Stored s) D.Zero
        (enough_init _ _)) as [fixed ok]. rewrite ok. eexists. reflexivity.
    - eexists. reflexivity. }
  destruct done as [o run]. exists o. split. exact run. apply refines. split.
  exact h. exists n. exact run.
Qed.
Print Assumptions index_spec.
Print Assumptions mark_ok.
Print Assumptions insert_trace.
Print Assumptions build_trace.
Print Assumptions fold_trace.
Print Assumptions sweep_trace.
Print Assumptions refines.
Print Assumptions complete.
End ReduceLink.

(* Low-level register executions of the existing extension routines.
   ghost is the symbolic decoding of the history of writes. It never
   supplies a tested bit to the clause loop. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Module ExtendLink.
Module E := ExtendProof.
Module X := NegativeExtend.
Module D := NegativeReduce.
Module F := FallbackUnsat.
Module S := NegativeSearch.
Record Reg : Type := mk { k:E.Word; v:E.Word; ghost:E.State }.
Definition exact_bits (a:Reg) :=
  forall i, k a i = X.K (ghost a) i /\ v a i = E.Stored (ghost a) i.
Definition request (d:Reg) :=
  forall i, k d i = X.K (ghost d) i /\
    (k d i=true -> v d i = E.Stored (ghost d) i).
Definition canonical (s:E.State) := mk (X.K s) (E.Stored s) s.
Lemma represented : forall s, exact_bits (canonical s).
Proof. intros s i. split; reflexivity. Qed.
Lemma as_request : forall a, exact_bits a -> request a.
Proof. intros a ok i. destruct (ok i) as [p q]. split. exact p. intros _. exact q. Qed.
Lemma unmasked : forall a b, request (mk a b (X.raw a b)).
Proof.
  intros a b i. simpl. unfold X.raw,X.K,E.Stored.
  destruct (a i); split; intros; try reflexivity; discriminate.
Qed.
Definition same (p q:E.Word) := forall i, p i = q i.
Lemma same_on : forall p q, same p q -> (X.On p <-> X.On q).
Proof.
  intros p q h. split; intros [i e]; exists i.
  - rewrite <- h. exact e.
  - rewrite h. exact e.
Qed.

(* BEGIN registers *)
Definition clash (a d:Reg) : E.Word := fun i => andb (andb (xorb (v a i) (v d i)) (k d i)) (k a i).
Definition work (a d:Reg) : E.Word := fun i => andb (k d i) (negb (k a i)).
Definition joinK (a d:Reg) : E.Word := fun i => orb (k a i) (k d i).
Definition joinV (a d:Reg) : E.Word := fun i => orb (v a i) (andb (v d i) (k d i)).
Definition satisfied (a:Reg) (c:X.Clause) : E.Word := fun i => andb (andb (xorb (v a i) (snd c i)) (fst c i)) (k a i).
Definition rest (a:Reg) (c:X.Clause) : E.Word := fun i => andb (fst c i) (negb (k a i)).
Definition setK (a:Reg) (m:E.Word) : E.Word := fun i => orb (k a i) (m i).
Definition setV (a:Reg) (c:X.Clause) (m:E.Word) : E.Word := fun i => orb (v a i) (andb (m i) (negb (snd c i))).
Definition put (p m:E.Word) : E.Word := fun i => orb (p i) (m i).
(* END registers *)
Definition join a d := mk (joinK a d) (joinV a d) (X.merge (ghost a) (ghost d)).
Definition write a c := mk (setK a (rest a c)) (setV a c (rest a c)) (X.force (ghost a) c).
Lemma read_raw : forall a b, (forall i, a i=false -> b i=false) ->
  exact_bits (mk a b (X.raw a b)).
Proof.
  intros a b z i. simpl. unfold X.K,X.raw,E.Stored.
  destruct (a i) eqn:h. split; reflexivity. split. reflexivity. exact (z i h).
Qed.
Lemma merge_bits : forall a d, exact_bits a -> request d ->
  same (clash a d) (X.conflict (ghost a) (ghost d)) /\
  same (work a d) (X.pending (ghost a) (ghost d)) /\ exact_bits (join a d).
Proof.
  intros a d sa sd.
  assert (laws : forall i,
    clash a d i=X.conflict (ghost a) (ghost d) i /\
    work a d i=X.pending (ghost a) (ghost d) i /\
    joinK a d i=X.mergedK (ghost a) (ghost d) i /\
    joinV a d i=X.mergedV (ghost a) (ghost d) i).
  { intro i. destruct (sa i) as [ak av]. destruct (sd i) as [dk dv].
    unfold clash,X.conflict,work,X.pending,joinK,X.mergedK,joinV,X.mergedV.
    rewrite ak,av,<- dk. destruct (k d i) eqn:bit.
    - rewrite (dv eq_refl). repeat split; reflexivity.
    - destruct (E.Stored (ghost a) i),(v d i),(E.Stored (ghost d) i);
        repeat split; reflexivity. }
  split. exact (fun i => proj1 (laws i)). split.
  exact (fun i => proj1 (proj2 (laws i))).
  intro i. destruct (laws i) as [_ [_ [mk0 mv0]]].
  pose proof (read_raw _ _ (fun j => proj1 (X.canonical_writes (ghost a) (ghost d)
       (v a,v d) (v a) j)) i) as H.
  change (joinK a d i=X.K (X.merge (ghost a) (ghost d)) i /\
          joinV a d i=E.Stored (X.merge (ghost a) (ghost d)) i).
  rewrite mk0,mv0. exact H.
Qed.
Lemma row_bits : forall a c, exact_bits a ->
  same (satisfied a c) (X.hit (ghost a) c) /\
  same (rest a c) (X.rem (ghost a) c) /\ exact_bits (write a c).
Proof.
  intros a c sa. split.
  - intro i. unfold satisfied,X.hit. destruct (sa i) as [ka va].
    rewrite ka,va. reflexivity.
  - assert (r:same (rest a c) (X.rem (ghost a) c)).
    { intro i. unfold rest,X.rem. rewrite (proj1 (sa i)). reflexivity. }
    split. exact r. intro i.
    pose proof (read_raw _ _ (fun j => proj2 (X.canonical_writes (ghost a) (ghost a)
         c (X.rem (ghost a) c) j)) i) as H.
    change (setK a (rest a c) i=X.K (X.force (ghost a) c) i /\
          setV a c (rest a c) i=E.Stored (X.force (ghost a) c) i).
    unfold setK,setV. rewrite (proj1 (sa i)),(proj2 (sa i)),r. exact H.
Qed.

(* Physical watch arrays use addresses 2*i + value. *)
Definition addr (i:nat) (b:bool) := 2*i + if b then 1 else 0.
Lemma addr_step : forall i b, addr (S i) b = S (S (addr i b)).
Proof.
  intros. unfold addr. rewrite Nat.mul_succ_r. rewrite Nat.add_comm with (n:=2*i) (m:=2).
  reflexivity.
Qed.
Lemma addr_equal : forall i j b d,
  Nat.eqb (addr i b) (addr j d) = andb (Nat.eqb i j) (Bool.eqb b d).
Proof.
  induction i as [|i ih]; intros [|j] b d.
  - destruct b,d; reflexivity.
  - rewrite addr_step. destruct b; reflexivity.
  - rewrite addr_step. destruct d; reflexivity.
  - rewrite !addr_step. exact (ih j b d).
Qed.
Definition Array := nat -> list X.Clause.
Definition append (u:Array) i b (c:X.Clause) : Array :=
  fun a => if Nat.eqb (addr i b) a then u a ++ (c::nil) else u a.
Definition view (u:Array) (w:X.Watch) := forall i b, u (addr i b) = w i b.
Inductive Pushes (c:X.Clause) : list nat -> Array -> Array -> Prop :=
| StopPush : forall u, Pushes c nil u u
| DoPush : forall i is0 u z, Pushes c is0 (append u i (snd c i) c) z ->
    Pushes c (i::is0) u z.
Inductive Load : list X.Clause -> Array -> Prop :=
| Empty : Load nil (fun _ => nil)
| Add : forall cs c keys u z, Load cs u -> Pushes c keys u z ->
   Load (cs++(c::nil)) z.
Lemma pushes_ok : forall c keys u z, Pushes c keys u z ->
  forall cs w, In c cs -> X.watched cs w -> view u w ->
   exists w', X.watched cs w' /\ view z w'.
Proof.
  intros c keys u z step. induction step as [u|i keys u z step ih]; intros cs w mem registered rel.
  - exists w. exact (conj registered rel).
  - apply (ih cs (X.push w i (snd c i) c) mem (X.PushWatch _ _ _ _ _ registered mem)).
    intros j d. unfold append,X.push. rewrite addr_equal,(rel j d). reflexivity.
Qed.
Lemma load_view : forall cs u, Load cs u -> forall full, incl cs full ->
  exists w, X.watched full w /\ view u w.
Proof.
  intros cs u run. induction run as [|cs c keys u z steps ih pushes]; intros full inc.
  - exists (fun _ _ => nil). split. constructor. intros i b. reflexivity.
  - assert (mem : In c full).
    { apply inc. apply in_or_app. right. left. reflexivity. }
    assert (part : incl cs full).
    { intros a in0. apply inc. apply in_or_app. left. exact in0. }
    destruct (ih full part) as [w [ok same0]].
    exact (pushes_ok _ _ _ _ pushes full w mem ok same0).
Qed.

(* A clear-low-bit walk counts the remaining positions. Any selected
   set position suffices. This covers both popcount and the one-bit test. *)
Definition clear (p:E.Word) (i:nat) : E.Word :=
  fun j => if Nat.eqb j i then false else p j.
Inductive Count : E.Word -> nat -> Prop :=
| Zero : forall m, ~ X.On m -> Count m 0
| Inc : forall (m:E.Word) i n, m i=true -> Count (clear m i) n -> Count m (S n).
Lemma count_one : forall m, Count m 1 -> forall p, same m p -> exists i, X.Only p i.
Proof.
  intros m h p rel. inversion h as [|m0 i n at_i rest0]; subst.
  inversion rest0 as [m1 off|]; subst. exists i. split.
  - rewrite <- rel. exact at_i.
  - intros j jyes. destruct (Nat.eq_dec j i) as [e|ne]. exact e.
    exfalso. apply off. exists j. unfold clear.
    apply Nat.eqb_neq in ne. rewrite ne,rel. exact jyes.
Qed.
Lemma count_more : forall m n, Count m (S (S n)) -> forall p, same m p -> X.Many p.
Proof.
  intros m n h p rel. inversion h as [|m0 i n0 at_i rest0]; subst.
  inversion rest0 as [|m1 j n1 at_j rest1]; subst.
  unfold clear in at_j. destruct (Nat.eqb j i) eqn:ne. discriminate.
  apply Nat.eqb_neq in ne. exists i,j. rewrite <- (rel i), <- (rel j).
  split. exact at_i. split. exact at_j. intro e. apply ne. symmetry. exact e.
Qed.
Definition LowFlow := (Reg * E.Word)%type.
Inductive ForEach : list X.Clause -> Reg -> E.Word -> option LowFlow -> Prop :=
| FinishRows : forall a p, ForEach nil a p (Some (a,p))
| Continue : forall c cs a p z, X.On (satisfied a c) -> ForEach cs a p z ->
    ForEach (c::cs) a p z
| EmptyRem : forall c cs a p, ~X.On (satisfied a c) -> ~X.On (rest a c) ->
    ForEach (c::cs) a p None
| One : forall c cs a p z, ~X.On (satisfied a c) -> Count (rest a c) 1 ->
    ForEach cs (write a c) (put p (rest a c)) z -> ForEach (c::cs) a p z
| Several : forall c cs a p z n, ~X.On (satisfied a c) -> Count (rest a c) (S (S n)) ->
    ForEach cs a p z -> ForEach (c::cs) a p z.
Definition ScanPost cs a q (z:option LowFlow) :=
  match z with
  | None => X.scan cs (ghost a) q None
  | Some (t,p) => exact_bits t /\ exists q', same p q' /\ X.scan cs (ghost a) q (Some (ghost t,q'))
  end.
Lemma scan_refines : forall cs a p z, ForEach cs a p z ->
  exact_bits a -> forall q, same p q -> ScanPost cs a q z.
Proof.
  intros cs a p z tr. induction tr as [a p|c cs a p z yes tr ih|c cs a p no none|
    c cs a p z no single tr ih|c cs a p z n no many tr ih]; intros ok q link.
  - split. exact ok. exists q. split. exact link. constructor.
  - destruct (row_bits a c ok) as [hit _].
    apply (proj1 (same_on _ _ hit)) in yes. specialize (ih ok q link).
    destruct z as [[t u]|].
    + destruct ih as [good [b [same0 sc]]]. split. exact good. exists b.
      split. exact same0. exact (X.HitSkip _ _ _ _ _ yes sc).
    + exact (X.HitSkip _ _ _ _ _ yes ih).
  - destruct (row_bits a c ok) as [hit [remaining _]].
    apply X.MissDead. intro h. exact (no (proj2 (same_on _ _ hit) h)).
    intro h. exact (none (proj2 (same_on _ _ remaining) h)).
  - destruct (row_bits a c ok) as [hit [remaining update]].
    assert (nh : ~X.On (X.hit (ghost a) c)) by
      (intro h; exact (no (proj2 (same_on _ _ hit) h))).
    destruct (count_one _ single _ remaining) as [i only].
    assert (fresh:same (put p (rest a c)) (X.queued q (X.rem (ghost a) c))).
    { intro j. unfold put,X.queued. rewrite link,remaining. reflexivity. }
    specialize (ih update _ fresh). destruct z as [[t u]|].
    + destruct ih as [good [b [same0 sc]]]. split. exact good. exists b.
      split. exact same0. exact (X.MissSingle _ _ _ _ _ i nh only sc).
    + exact (X.MissSingle _ _ _ _ _ i nh only ih).
  - destruct (row_bits a c ok) as [hit [remaining update]].
    assert (nh : ~X.On (X.hit (ghost a) c)) by
      (intro h; exact (no (proj2 (same_on _ _ hit) h))).
    pose proof (count_more _ _ many _ remaining) as two.
    specialize (ih ok _ link). destruct z as [[t u]|].
    + destruct ih as [good [b [same0 sc]]]. split. exact good. exists b.
      split. exact same0. exact (X.MissMany _ _ _ _ _ nh two sc).
    + exact (X.MissMany _ _ _ _ _ nh two ih).
Qed.

Definition bucket (u:Array) i (a:Reg) := u (addr i (v a i)).
Inductive Pending (u:Array) : Reg -> E.Word -> option Reg -> Prop :=
| Exhausted : forall a p, ~X.On p -> Pending u a p (Some a)
| Failed : forall a (p:E.Word) i, p i=true ->
    ForEach (bucket u i a) a (clear p i) None -> Pending u a p None
| Another : forall a (p:E.Word) i b r z, p i=true ->
    ForEach (bucket u i a) a (clear p i) (Some (b,r)) ->
    Pending u b r z -> Pending u a p z.
Definition project (o:option Reg) := option_map ghost o.
Definition valid (o:option Reg) := match o with None => True | Some a => exact_bits a end.
Lemma clears : forall p q i, same p q -> same (clear p i) (X.remove q i).
Proof.
  intros p q i h j. unfold clear,X.remove.
  destruct (Nat.eq_dec i j) as [eq|ne].
  - subst. rewrite Nat.eqb_refl. reflexivity.
  - assert (e : Nat.eqb j i=false) by (apply Nat.eqb_neq; congruence).
    rewrite e. exact (h j).
Qed.
Lemma pending_refines : forall u a p z, Pending u a p z ->
  exact_bits a -> forall q w, same p q -> view u w ->
  valid z /\ X.drain w (ghost a) q (project z).
Proof.
  intros u a p z tr. induction tr as [a p off|a p i at_i sc|
     a p i b r z at_i sc dr ih]; intros ok q w rel tables.
  - split. exact ok. apply X.EndDrain. intro h. exact (off (proj2 (same_on _ _ rel) h)).
  - unfold bucket in sc. rewrite tables,(proj2 (ok i)) in sc.
    rewrite rel in at_i. split. exact I.
    exact (X.DeadDrain w _ _ i at_i (scan_refines _ _ _ _ sc ok _ (clears _ _ i rel))).
  - unfold bucket in sc. rewrite tables,(proj2 (ok i)) in sc.
    rewrite rel in at_i.
    destruct (scan_refines _ _ _ _ sc ok _ (clears _ _ i rel)) as [good [r' [same0 t]]].
    destruct (ih good r' w same0 tables) as [out run].
    split. exact out. exact (X.NextDrain w _ _ i _ _ _ at_i t run).
Qed.

Definition Iteration u a d t := ~X.On (clash a d) /\
   Pending u (join a d) (work a d) t.
Lemma round_refines : forall u a d t, Iteration u a d t ->
  exact_bits a -> request d -> forall w, view u w ->
  ~X.On (X.conflict (ghost a) (ghost d)) /\ valid t /\
  X.drain w (X.merge (ghost a) (ghost d)) (X.pending (ghost a) (ghost d)) (project t).
Proof.
  intros u a d t [nc steps] sa sd w table.
  destruct (merge_bits _ _ sa sd) as [cc [pp merge]].
  split. intro clash0. exact (nc (proj2 (same_on _ _ cc) clash0)).
  exact (pending_refines _ _ _ _ steps merge _ _ pp table).
Qed.
Definition Reducer := nat -> E.State -> S.DB -> option E.State -> Prop.
Definition Conforms (rr:Reducer) := forall n a q o, rr n a q o -> D.Run n a q o.
Inductive Execute (rr:Reducer) (n:nat) (q:S.DB) (u:Array) :
   Reg -> Reg -> option Reg -> Prop :=
| ConflictExit : forall a d, X.On (clash a d) -> Execute rr n q u a d None
| DrainExit : forall a d, Iteration u a d None -> Execute rr n q u a d None
| Bypass : forall a d b, Iteration u a d (Some b) -> q=nil ->
    Execute rr n q u a d (Some b)
| ReduceExit : forall a d b, Iteration u a d (Some b) -> q<>nil ->
    rr n (ghost b) q None -> Execute rr n q u a d None
| Done : forall a d b fixed, Iteration u a d (Some b) -> q<>nil ->
    rr n (ghost b) q (Some fixed) -> ~X.On (X.K fixed) ->
    Execute rr n q u a d (Some b)
| Retry : forall a d b fixed z, Iteration u a d (Some b) -> q<>nil ->
    rr n (ghost b) q (Some fixed) -> X.On (X.K fixed) ->
    Execute rr n q u b (canonical fixed) z -> Execute rr n q u a d z.

Theorem execute_refines : forall rr, Conforms rr -> forall n q u a d z,
   Execute rr n q u a d z -> exact_bits a -> request d -> forall w, view u w ->
   valid z /\ X.run w (F.algebra n q) (ghost a) (ghost d) (project z).
Proof.
  intros rr conform n q u a d z h.
  induction h as [a d clash0|a d r|a d b r skip|a d b r eqs red|
        a d b fixed r eqs red none|a d b fixed z r eqs red on again ih];
    intros ok req w rel.
  - destruct (merge_bits _ _ ok req) as [cc _]. split. exact I.
    apply X.Clash. exact (proj1 (same_on _ _ cc) clash0).
  - destruct (round_refines _ _ _ _ r ok req w rel) as [nc [_ dr]].
    split. exact I. exact (X.WatchDead w (F.algebra n q) _ _ nc dr).
  - destruct (round_refines _ _ _ _ r ok req w rel) as [nc [good dr]].
    split. exact good. exact (X.NoEqs w (F.algebra n q) _ _ (ghost b) nc dr).
  - destruct (round_refines _ _ _ _ r ok req w rel) as [nc [good dr]].
    split. exact I. exact (X.AlgebraDead w (F.algebra n q) _ _ (ghost b) nc dr
      (conform _ _ _ _ red)).
  - destruct (round_refines _ _ _ _ r ok req w rel) as [nc [good dr]].
    split. exact good. exact (X.NoUnits w (F.algebra n q) _ _ (ghost b) fixed nc dr
      (conform _ _ _ _ red) none).
  - destruct (round_refines _ _ _ _ r ok req w rel) as [nc [good dr]].
    destruct (ih good (as_request _ (represented fixed)) w rel) as [new step].
    split. exact new. exact (X.Restart w (F.algebra n q) _ _ (ghost b) fixed _
        nc dr (conform _ _ _ _ red) on step).
Qed.
Definition Call (rr:Reducer) (n:nat) (cs:F.Rows) (q:S.DB)
  (s d:E.State) (o:option E.State) :=
  exists u a req z,
    Load cs u /\ exact_bits a /\ request req /\ Execute rr n q u a req z /\
    s=ghost a /\ d=ghost req /\ o=project z.
Theorem call_refines : forall rr, Conforms rr -> forall n cs q s d o,
  Call rr n cs q s d o -> F.call n cs q s d o.
Proof.
  intros rr conform n cs q s d o [u [a [req [z [start [ok [bound [tr [-> [-> ->]]]]]]]]]].
  destruct (load_view _ _ start cs (fun c mem => mem)) as [w [reg rel]].
  exists w. split. exact reg.
  exact (proj2 (execute_refines _ conform _ _ _ _ _ _ tr ok bound _ rel)).
Qed.
Print Assumptions unmasked.
Print Assumptions merge_bits.
Print Assumptions row_bits.
Print Assumptions addr_equal.
Print Assumptions load_view.
Print Assumptions scan_refines.
Print Assumptions pending_refines.
Print Assumptions execute_refines.
Print Assumptions call_refines.

(* The initial pass on singletons reads the two physical words directly. *)
(* BEGIN unit expressions *)
Definition occupied (a:Reg) (c:X.Clause) : E.Word := fun i => andb (k a i) (fst c i).
Definition met (a:Reg) (c:X.Clause) : E.Word := fun i => andb (andb (xorb (v a i) (snd c i)) (k a i)) (fst c i).
(* END unit expressions *)
Definition add_unit a c := mk (setK a (fst c)) (setV a c (fst c)) (X.unitWrite (ghost a) c).
Lemma unit_bits : forall a c, exact_bits a ->
  same (occupied a c) (X.taken (ghost a) c) /\
  same (met a c) (X.met (ghost a) c) /\ exact_bits (add_unit a c).
Proof.
  intros a c sa. split.
  - intro i. unfold occupied,X.taken. rewrite (proj1 (sa i)). reflexivity.
  - split.
    + intro i. unfold met,X.met. rewrite (proj1 (sa i)),(proj2 (sa i)). reflexivity.
    + intro i.
      pose proof (read_raw _ _ (fun j => proj2 (X.canonical_writes (ghost a) (ghost a)
          c (fst c) j)) i) as H.
      change (setK a (fst c) i=X.K (X.unitWrite (ghost a) c) i /\
           setV a c (fst c) i=E.Stored (X.unitWrite (ghost a) c) i).
      unfold setK,setV. rewrite (proj1 (sa i)),(proj2 (sa i)). exact H.
Qed.
Inductive UnitLoop : list X.Clause -> Reg -> option Reg -> Prop :=
| NoneLeft : forall a, UnitLoop nil a (Some a)
| NoBits : forall c cs a, ~X.On (fst c) -> UnitLoop (c::cs) a None
| Multiple : forall c cs a n z, Count (fst c) (S (S n)) -> UnitLoop cs a z ->
   UnitLoop (c::cs) a z
| Satisfied : forall c cs a z, Count (fst c) 1 -> X.On (met a c) -> UnitLoop cs a z ->
   UnitLoop (c::cs) a z
| Taken : forall c cs a, Count (fst c) 1 -> ~X.On (met a c) -> X.On (occupied a c) ->
   UnitLoop (c::cs) a None
| Assign : forall c cs a z, Count (fst c) 1 -> ~X.On (met a c) ->
   ~X.On (occupied a c) -> UnitLoop cs (add_unit a c) z -> UnitLoop (c::cs) a z.
Lemma unit_loop : forall cs a z, UnitLoop cs a z -> exact_bits a ->
   valid z /\ X.units cs (ghost a) (project z).
Proof.
  intros cs a z tr. induction tr as [a|c cs a off|c cs a n z cnt tr ih|
      c cs a z cnt yes tr ih|c cs a cnt no clash0|
      c cs a z cnt no free tr ih]; intro ok.
  - split. exact ok. constructor.
  - split. exact I. apply X.UnitsZero. exact off.
  - destruct (ih ok) as [good run]. split. exact good.
    exact (X.UnitsMany _ _ _ _ (count_more _ _ cnt (fst c) (fun _ => eq_refl)) run).
  - destruct (count_one _ cnt (fst c) (fun _ => eq_refl)) as [i only].
    destruct (unit_bits _ c ok) as [_ [hit _]].
    destruct (ih ok) as [good run]. split. exact good.
    exact (X.UnitsMet _ _ _ _ i only (proj1 (same_on _ _ hit) yes) run).
  - destruct (count_one _ cnt (fst c) (fun _ => eq_refl)) as [i only].
    destruct (unit_bits _ c ok) as [t [hit _]]. split. exact I.
    exact (X.UnitsDead _ _ _ i only (fun h => no (proj2 (same_on _ _ hit) h))
      (proj1 (same_on _ _ t) clash0)).
  - destruct (count_one _ cnt (fst c) (fun _ => eq_refl)) as [i only].
    destruct (unit_bits _ c ok) as [t [hit next]].
    destruct (ih next) as [good run]. split. exact good.
    exact (X.UnitsWrite _ _ _ _ i only (fun h => no (proj2 (same_on _ _ hit) h))
      (fun h => free (proj2 (same_on _ _ t) h)) run).
Qed.
Definition Units cs o := exists z, UnitLoop cs (canonical X.blank) z /\ o=project z.
Theorem units_refine : forall cs out, Units cs out -> X.units cs X.blank out.
Proof.
  intros cs out [z [steps ->]].
  exact (proj2 (unit_loop _ _ _ steps (represented X.blank))).
Qed.
Print Assumptions unit_loop.
Print Assumptions units_refine.
End ExtendLink.

(* The combined-mode search control projected from the pinned C++ bodies. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module SearchLink.
Module E := ExtendProof.
Module N := NegativeSearch.
Definition Callback := N.DB -> E.State -> E.State -> option E.State -> Prop.
Definition Halt := E.State -> Prop.
Definition Repair := N.DB -> E.State -> E.State -> Prop.
Definition Known (s:E.State) (i:nat) :=
  match s i with Some _ => true | None => false end.
Definition active (w:E.Word) := exists i, w i = true.
Definition hit (o:option E.State) := match o with Some _ => true | None => false end.
Definition Cache := (E.State*E.State)%type.
Inductive Choice := Finish (o:option E.State) | Pass (a b:E.State).
(* BEGIN checked source projection *)
Definition root (depth:nat) := Nat.eqb depth 0.
Definition budget (native:bool) depth := if root depth then 10 else if native then 1 else 4.
Definition decide (l r:option E.State) :=
  if andb (negb (hit l)) (negb (hit r)) then Finish None else
  if orb (negb (hit l)) (negb (hit r)) then Finish (if hit l then l else r)
  else match l,r with Some a,Some b => Pass a b | _,_ => Finish None end.
Definition save (j:nat) (old:Cache) (a b:E.State) := if Nat.eqb j 0 then (a,b) else old.
Definition both (s a b:E.State) t i :=
  andb (andb (Known a i) (Known b i)) (negb (orb (Known s i) (N.bit t i))).
Definition same (s a b:E.State) t i :=
  andb (both s a b t i) (negb (xorb (E.Stored a i) (E.Stored b i))).
Definition request (s a b:E.State) t : E.State :=
  fun i => if same s a b t i then Some (E.Stored a i) else None.
Definition link (t i:nat) (a:E.State) := (E.Sum (N.bit t) (N.bit i), E.Stored a i).
Definition eligible (depth:nat) (q:N.DB) (w:E.Word) :=
  root depth=true /\ active w /\ length q < 256.
Definition preferred (yes:bool) (p:Cache) :=
  ((if yes then snd p else fst p),(if yes then fst p else snd p)).
(* END checked source projection *)

Lemma stored_known : forall s i, Known s i=true -> s i=Some (E.Stored s i).
Proof.
  intros s i. unfold Known,E.Stored. destruct (s i); intro h.
  reflexivity. discriminate.
Qed.
Lemma both_info : forall s a b t i, both s a b t i = true ->
    a i = Some (E.Stored a i) /\ b i = Some (E.Stored b i) /\ i<>t.
Proof.
  intros s a b t i h. unfold both in h.
  apply andb_true_iff in h. destruct h as [k test]. apply andb_true_iff in k.
  split. exact (stored_known a i (proj1 k)). split. exact (stored_known b i (proj2 k)).
  intros e. subst i. unfold N.bit in test. destruct (Nat.eq_dec t t).
  destruct (Known s t); discriminate. contradiction.
Qed.
Lemma same_common : forall s a b t, N.Common a b (request s a b t).
Proof.
  intros s a b t i v h. unfold request in h. destruct (same s a b t i) eqn:k; [|discriminate].
  injection h as ev. subst v. unfold same in k. apply andb_true_iff in k.
  destruct k as [k eq]. destruct (both_info s a b t i k) as [A [B neq]].
  split. exact A. rewrite B. destruct (E.Stored a i),(E.Stored b i); try discriminate; reflexivity.
Qed.
Lemma union_bit : forall i t, i<>t -> forall j,
  orb (N.bit t j) (N.bit i j) = E.Sum (N.bit t) (N.bit i) j.
Proof.
  intros i t d j. unfold E.Sum,N.bit.
  destruct (Nat.eq_dec j t),(Nat.eq_dec j i); try congruence; reflexivity.
Qed.
Lemma link_origin : forall n s a b t i, t<n -> i<n ->
  ~active (same s a b t) -> both s a b t i=true ->
  N.Origin n t a b (fst (link t i a)) (snd (link t i a)).
Proof.
  intros n s a b t i ti ii nosame yes.
  destruct (both_info s a b t i yes) as [A [B neq]].
  assert (opposite : E.Stored b i=negb (E.Stored a i)).
  { destruct (E.Stored a i) eqn:av,(E.Stored b i) eqn:bv; try reflexivity;
    exfalso; apply nosame; exists i; unfold same; rewrite yes,av,bv; reflexivity. }
  exists i. split. exact ti. split. exact ii. split. exact neq. split. exact A.
  split. rewrite B,opposite. reflexivity. reflexivity.
Qed.

(* A todo iteration may consume an arbitrary set bit. Existing support
   comparisons may suppress an append. No equation is removed. *)
Inductive Adds (n t:nat) (s a b:E.State) : N.DB -> list nat -> N.DB -> bool -> Prop :=
| Empty : forall q, Adds n t s a b q [] q false
| Skip : forall q i ix q' changed,
    Adds n t s a b q ix q' changed -> Adds n t s a b q (i::ix) q' changed
| Append : forall q i ix q' changed,
    Adds n t s a b (q ++ [link t i a]) ix q' changed ->
    Adds n t s a b q (i::ix) q' true.
Lemma adds_sound : forall n t s a b q xs q' changed,
  Adds n t s a b q xs q' changed -> t<n -> ~ active (same s a b t) ->
  Forall (fun i => i<n /\ both s a b t i=true) xs ->
  (exists es, q'=q++es /\ N.Batch n t a b es) /\ (changed=false -> q'=q).
Proof.
  intros n t s a b q xs q' changed tr.
  induction tr as [q|q i ix q' y tail ih|q i ix q' y tail ih]; intros ti no bits.
  - split. exists []. split. rewrite app_nil_r. reflexivity.
    intros m v mem. contradiction. reflexivity.
  - inversion bits; subst. apply ih; assumption.
  - inversion bits as [|ii rest prop remain]; subst.
    destruct (ih ti no remain) as [[es [eq valid]] _]. split.
    + exists (link t i a::es). split.
      * rewrite eq, <-app_assoc. reflexivity.
      * intros m v [item|inTail].
        -- pose proof (link_origin n s a b t i ti (proj1 prop) no (proj2 prop)) as origin.
           rewrite item in origin. exact origin.
        -- exact (valid _ _ inTail).
    + discriminate.
Qed.

(* Probe execution, including the actual cached pair and selected requests. *)
Inductive Signal := Capture | Jump (o:option E.State) | Exhausted (pair:Cache).
Section Calls.
Variable n:nat.
Variable ext:Callback.
Variable stop:Halt.
Variable commit:Repair.
Definition observe (depth:nat) q s a b t q' changed :=
  ~active (same s a b t) /\
  ((q'=q /\ changed=false) \/
   (eligible depth q (both s a b t) /\
    exists xs, Forall (fun i => i<n /\ both s a b t i=true) xs /\
       Adds n t s a b q xs q' changed)).
Inductive Walk (depth:nat) (q:N.DB) (s:E.State) :
    nat -> list nat -> Cache -> N.DB -> Signal -> Prop :=
| Exhaust : forall j old, Walk depth q s j [] old q (Exhausted old)
| Seen : forall j t ts old q', Walk depth q s j (t::ts) old q' Capture
| Miss : forall j t ts old l r o,
    ext q s (N.ask t false) l -> ext q s (N.ask t true) r ->
    decide l r=Finish o -> Walk depth q s j (t::ts) old q (Jump o)
| Common : forall j t ts old l r a b o,
    ext q s (N.ask t false) l -> ext q s (N.ask t true) r ->
    decide l r=Pass a b -> active (same s a b t) ->
    ext q s (request s a b t) o -> Walk depth q s j (t::ts) old q (Jump o)
| NewRows : forall j t ts old l r a b q' o,
    ext q s (N.ask t false) l -> ext q s (N.ask t true) r ->
    decide l r=Pass a b -> observe depth q s a b t q' true ->
    ext q' s N.Blank o -> Walk depth q s j (t::ts) old q' (Jump o)
| More : forall j t ts old l r a b q1 q2 res,
    ext q s (N.ask t false) l -> ext q s (N.ask t true) r ->
    decide l r=Pass a b -> observe depth q s a b t q1 false ->
    Walk depth q1 s (S j) ts (save j old a b) q2 res ->
    Walk depth q s j (t::ts) old q2 res.
Definition Probes (native:bool) depth q s q' outcome :=
  exists order, order<>[] /\ Forall (fun t => t<n) order /\
  Walk depth q s 0 (firstn (budget native depth) order) (N.Blank,N.Blank) q' outcome.
Inductive Transfer := Win | Back (o:option E.State) | Fork (p:Cache).
Inductive Round (native:bool) (depth:nat) (q:N.DB) (s:E.State) :
   N.DB -> Transfer -> Prop :=
| Found : forall q', Round native depth q s q' Win
| Halted : stop s -> Round native depth q s q (Back None)
| Take : forall q' o, Probes native depth q s q' (Jump o) ->
    Round native depth q s q' (Back o)
| Recommit : forall q' p u, Probes native depth q s q' (Exhausted p) ->
    root depth=true -> commit q' s u -> Round native depth q s q' (Back (Some u))
| Branch : forall q' p yes, Probes native depth q s q' (Exhausted p) ->
    Round native depth q s q' (Fork (preferred yes p)).

(* An OR invokes the second child only when its first result is false.
   Propagate the actual equation list from the first child to the second. *)
Inductive Run (native:bool) : nat -> N.DB -> E.State -> bool -> N.DB -> Prop :=
| ReturnTrue : forall d q s q', Round native d q s q' Win -> Run native d q s true q'
| ReturnFalse : forall d q s q', Round native d q s q' (Back None) -> Run native d q s false q'
| Continue : forall d q s q1 u result q2,
    Round native d q s q1 (Back (Some u)) ->
    Run native d q1 u result q2 -> Run native d q s result q2
| ShortCircuit : forall d q s q1 u v q2,
    Round native d q s q1 (Fork (u,v)) ->
    Run native (S d) q1 u true q2 -> Run native d q s true q2
| OtherChild : forall d q s q1 u v q2 result q3,
    Round native d q s q1 (Fork (u,v)) -> Run native (S d) q1 u false q2 ->
    Run native (S d) q2 v result q3 -> Run native d q s result q3.

Variable ext':Callback.
Variable stop':Halt.
Variable commit':Repair.
Hypothesis extref : forall q s d o, ext q s d o -> ext' q s d o.
Hypothesis stopref : forall s, stop s -> stop' s.
Hypothesis commitref : forall q s u, commit q s u -> commit' q s u.
Definition cached q s c :=
   exists t, N.trials ext' q s t (Some (fst c)) (Some (snd c)).
Definition pending q s j (ix:list nat) old :=
   (j=0 /\ ix<>[]) \/ cached q s old.
Definition Goes (d:nat) q s := N.Iter n ext' stop' commit' (root d) q s.
Definition erased d q s q' event :=
  match event with
  | Capture => True
  | Jump o => Goes d q s q' (N.Again o)
  | Exhausted c => q'=q /\ cached q s c
  end.
Lemma successful : forall q s t l r a b,
    ext q s (N.ask t false) l -> ext q s (N.ask t true) r ->
    decide l r = Pass a b -> N.trials ext' q s t (Some a) (Some b).
Proof.
  intros q s t [u|] [v|] a b L R e; try discriminate.
  inversion e; subst. split. exact (extref _ _ _ _ L). exact (extref _ _ _ _ R).
Qed.
Lemma skipped : forall d q s a b t q', observe d q s a b t q' false -> t<n -> q'=q.
Proof.
  intros d q s a b t q' [no [[eq _]|[gate [xs [bits changes]]]]] ti.
  - exact eq.
  - exact (proj2 (adds_sound _ _ _ _ _ _ _ _ _ changes ti no bits) eq_refl).
Qed.
Lemma advance : forall q s j t ts old a b,
  pending q s j (t::ts) old -> N.trials ext' q s t (Some a) (Some b) ->
  pending q s (S j) ts (save j old a b).
Proof.
  intros q s [|j] t ts old a b P good.
  - right. exists t. exact good.
  - destruct P as [[eq h]|ok]. discriminate. right. exact ok.
Qed.
Theorem erase_walk : forall d q s j ix old q' event, Walk d q s j ix old q' event ->
  pending q s j ix old -> Forall (fun t => t<n) ix -> erased d q s q' event.
Proof.
  intros d q s j ix old q' event w.
  induction w as [q s j old|q s j t ts old q'|
    q s j t ts old l r o L R action|q s j t ts old l r a b o L R act same' call|
    q s j t ts old l r a b q' o L R act gate call|
    q s j t ts old l r a b q1 q2 res L R act gate rest ih]; intros prior bounds.
  - destruct prior as [[z ne]|ok]. contradiction. exact (conj eq_refl ok).
  - exact I.
  - assert (tr : N.trials ext' q s t l r).
    { split. exact (extref _ _ _ _ L). exact (extref _ _ _ _ R). }
    destruct l as [a|],r as [b|]; inversion action; subst o.
    + exact (N.FailedRight _ _ _ _ _ _ _ _ _ tr).
    + exact (N.FailedLeft _ _ _ _ _ _ _ _ _ tr).
    + exact (N.FailedLeft _ _ _ _ _ _ _ _ _ tr).
  - exact (N.Shared _ _ _ _ _ _ _ _ _ _ _ _
      (successful _ _ _ _ _ _ _ L R act) (same_common s a b t) (extref _ _ _ _ call)).
  - inversion bounds as [|i tail ti bd]; subst.
    destruct gate as [no [[eq ne]|[[atroot size] [xs [bits changes]]]]]. discriminate.
    destruct (proj1 (adds_sound _ _ _ _ _ _ _ _ _ changes ti no bits)) as [es [eq batch]].
    subst q'. unfold erased,Goes. rewrite atroot.
    exact (N.Learned _ _ _ _ _ _ _ _ _ _ _
      (successful _ _ _ _ _ _ _ L R act) batch (extref _ _ _ _ call)).
  - inversion bounds as [|i tail ti bd]; subst.
    pose proof (skipped _ _ _ _ _ _ _ gate ti) as eq. subst q1.
    apply ih. exact (advance _ _ _ _ _ _ _ _ prior (successful _ _ _ _ _ _ _ L R act)).
    exact bd.
Qed.
Lemma cap_valid : forall k xs, Forall (fun i => i<n) xs -> Forall (fun i => i<n) (firstn k xs).
Proof.
  intros k. induction k as [|k ih]; intros xs valid.
  - constructor.
  - destruct xs as [|a rest]. constructor. simpl. inversion valid; subst. constructor.
    assumption. apply ih. assumption.
Qed.
Lemma probe_summary : forall native depth q s q' outcome,
   Probes native depth q s q' outcome -> erased depth q s q' outcome.
Proof.
  intros native d q s q' outcome [order [ne [valid walk]]].
  refine (erase_walk _ _ _ _ _ _ _ _ walk _ (cap_valid _ _ valid)).
  left. split. reflexivity. destruct order as [|t ts]. contradiction.
  unfold budget. destruct (root d), native; discriminate.
Qed.
Definition summary d q s q' y :=
  match y with
  | Win => True
  | Back o => Goes d q s q' (N.Again o)
  | Fork (a,b) => Goes d q s q' (N.Both a b)
  end.
Theorem round_summary : forall native d q s q' y,
  Round native d q s q' y -> summary d q s q' y.
Proof.
  intros native d q s q' y tr.
  destruct tr as [q'|endcheck|q' o walk|q' p u walk top ok|q' p pref walk].
  - exact I.
  - exact (N.EndCheck _ _ _ _ _ _ _ (stopref _ endcheck)).
  - exact (probe_summary _ _ _ _ _ _ walk).
  - destruct (probe_summary _ _ _ _ _ _ walk) as [eq _]. subst q'.
    unfold summary,Goes. rewrite top. exact (N.Repaired _ _ _ _ _ _ _ (commitref _ _ _ ok)).
  - destruct (probe_summary _ _ _ _ _ _ walk) as [eq [t tr]]. subst q'.
    exact (N.Divide _ _ _ _ _ _ _ t _ _ pref tr).
Qed.
Theorem erase_run : forall native depth q s result last,
    Run native depth q s result last -> result=false ->
    N.Reject n ext' stop' commit' (root depth) q s last.
Proof.
  intros native depth q s result last r.
  induction r as [d q s q' win|d q s q' reject|d q s q1 u result q2 turn rr ih|
    d q s q1 u v q2 turn first ih|d q s q1 u v q2 result q3 turn first ih second jh]; intro bad.
  - discriminate.
  - exact (N.Immediate _ _ _ _ _ _ _ _ (round_summary _ _ _ _ _ _ reject)).
  - eapply N.Restart. exact (round_summary _ _ _ _ _ _ turn). exact (ih bad).
  - discriminate.
  - eapply N.Children. exact (round_summary _ _ _ _ _ _ turn).
    exact (ih eq_refl). exact (jh bad).
Qed.
Theorem negative_refines : forall native depth q s last,
    Run native depth q s false last ->
    N.Reject n ext' stop' commit' (Nat.eqb depth 0) q s last.
Proof. intros native depth q s last r. exact (erase_run _ _ _ _ _ _ r eq_refl). Qed.
End Calls.
Theorem negative_run : forall n ext stop commit native depth q s last,
    Run n ext stop commit native depth q s false last ->
    N.Reject n ext stop commit (Nat.eqb depth 0) q s last.
Proof.
  intros n ext stop commit.
  exact (negative_refines n ext stop commit ext stop commit
    (fun _ _ _ _ h => h) (fun _ h => h) (fun _ _ _ h => h)).
Qed.
Print Assumptions same_common.
Print Assumptions union_bit.
Print Assumptions link_origin.
Print Assumptions adds_sound.
Print Assumptions erase_walk.
Print Assumptions probe_summary.
Print Assumptions round_summary.
Print Assumptions negative_refines.
Print Assumptions negative_run.
End SearchLink.

(* Native Adapter rewrite. Indices are the zero-based images of abs(lit).
   The second coordinate is true for a negative signed integer. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module AdapterLink.
Module N := NativeRewrite.
Module H := RewriteRef.
Definition subset (p q:N.Row) := forall u, In u p -> In u q.
Definition same (p q:N.Row) := subset p q /\ subset q p.
Definition without (c:N.Row) (z:N.Lit) :=
  filter (fun x => if N.eqLit x z then false else true) c.
Definition Pad := list (N.Row * N.Lit).
Definition Bins := list N.Row.
(* Set insertions are recorded as a history. Repeated writes are harmless.
   A successful lookup must name an earlier entry with the same set. *)
Inductive Collect (f:N.Formula) : Bins -> Pad -> Prop :=
| Start : Collect f [] []
| Binary : forall bs ps c, Collect f bs ps -> In c f -> length c = 2 ->
    Collect f (c::bs) ps
| Remember : forall bs ps c z, Collect f bs ps -> In c f -> length c = 3 -> In z c ->
    Collect f bs ((without c z,z)::ps)
| Hit : forall bs ps c z old, Collect f bs ps -> In c f -> length c = 3 ->
    In z c -> In (old,N.opp z) ps -> same old (without c z) ->
    Collect f (without c z::bs) ((without c z,z)::ps).

Lemma pads : forall f bs ps, Collect f bs ps ->
  forall p z, In (p,z) ps -> exists c, In c f /\ p = without c z.
Proof.
  intros f bs ps h.
  induction h as [|bs ps c h ih inF l|bs ps c x h ih inF l mem|
      bs ps c x old h ih inF l mem prev eq]; intros p z key.
  - contradiction.
  - exact (ih _ _ key).
  - destruct key as [e|earlier]. inversion e; subst. exists c. auto. exact (ih _ _ earlier).
  - destruct key as [e|earlier]. inversion e; subst. exists c. auto. exact (ih _ _ earlier).
Qed.
Lemma without_case : forall c x z, In x c -> In x (without c z) \/ x=z.
Proof.
  intros c x z hx. unfold without. destruct (N.eqLit x z) as [eq|ne].
  - right. exact eq.
  - left. apply filter_In. split. exact hx. destruct (N.eqLit x z); congruence.
Qed.
Lemma pair_made : forall f bs ps, Collect f bs ps ->
 forall p a b, In p bs -> subset p [a;b] -> H.made f a b.
Proof.
  intros f bs ps h.
  induction h as [|bs ps c h ih inF l|bs ps c x h ih inF l mem|
      bs ps c x old h ih inF l mem prev eq]; intros p a b seen sub.
  - contradiction.
  - destruct seen as [<-|seen].
    + apply H.from_two. exists c. split. exact inF. intros u hu.
      destruct (sub u hu) as [e|[e|no]]; [left; symmetry|right; symmetry|contradiction]; assumption.
    + exact (ih _ _ _ seen sub).
  - exact (ih _ _ _ seen sub).
  - destruct seen as [<-|seen].
    + destruct (pads _ _ _ h _ _ prev) as [other [inside pr]].
      apply (H.from_three f a b x).
      * exists c. split. exact inF. intros u hu.
        destruct (without_case c u x hu) as [hit| ->].
        -- destruct (sub _ hit) as [e|[e|no]]; [left; symmetry|right; left; symmetry|contradiction]; assumption.
        -- right. right. reflexivity.
      * exists other. split. exact inside. intros u hu.
        destruct (without_case other u (N.opp x) hu) as [hit| ->].
        -- rewrite <- pr in hit. destruct (sub _ (proj1 eq _ hit)) as [e|[e|no]];
             [left; symmetry|right; left; symmetry|contradiction]; assumption.
        -- right. right. reflexivity.
    + exact (ih _ _ _ seen sub).
Qed.

Definition Edges := list (nat * nat * bool).
Definition put (g:Edges) : H.Link := fun i j d => In (i,j,d) g.
Definition has (bs:Bins) (p:N.Row) := exists c, In c bs /\ same c p.
Inductive Build (bs:Bins) : Edges -> Prop :=
| InitGraph : Build bs []
| Append : forall g i j a b, Build bs g ->
    has bs [(i,a);(j,b)] -> has bs [(i,negb a);(j,negb b)] ->
    Build bs ((i,j,Bool.eqb a b)::g).

Definition provenance (f:N.Formula) (p:H.Link) :=
  forall i j d, p i j d -> exists a b, H.made f (i,a) (j,b) /\
   H.made f (i,negb a) (j,negb b) /\ d = negb (xorb a b).
Theorem origins : forall f bs ps g, Collect f bs ps -> Build bs g -> provenance f (put g).
Proof.
  intros f bs ps g log built. induction built as [|g i j a b before ih p q].
  - intros i j d none. inversion none.
  - intros u v d key. destruct key as [eq|prev].
    + inversion eq; subst. exists a,b.
      destruct p as [pair [seen [sub _]]]. destruct q as [anti [other [sub' _]]].
      split. exact (pair_made _ _ _ log _ _ _ seen sub).
      split. exact (pair_made _ _ _ log _ _ _ other sub').
      destruct a,b; reflexivity.
    + exact (ih _ _ _ prev).
Qed.

(* g is stored newest first. The two endpoint appends add both directions
   to their adjacency lists in the same order as the graph loop. *)
Definition Out := list (nat * bool).
Definition endpoint (i a b:nat) (d:bool) : Out :=
  if Nat.eq_dec i a then [(b,d)] else [].
Fixpoint graph (g:Edges) (i:nat) : Out :=
  match g with
  | [] => []
  | (a,b,d)::gs => graph gs i ++ endpoint i a b d ++ endpoint i b a d
  end.
Lemma endpoint_spec : forall i a b d j e, In (j,e) (endpoint i a b d) <->
  (a,b,d)=(i,j,e).
Proof.
  intros i a b d j e. unfold endpoint. destruct (Nat.eq_dec i a) as [->|ne].
  - simpl. split. intros [x|no]. inversion x. reflexivity. contradiction.
    intro eq. inversion eq. left. reflexivity.
  - simpl. split. contradiction. intro eq. inversion eq. subst. congruence.
Qed.
Lemma graph_spec : forall g i j d, In (j,d) (graph g i) <-> H.adj (put g) i j d.
Proof.
  induction g as [|[[a b] e] g ih]; intros i j d.
  - unfold H.adj,put. simpl. tauto.
  - simpl graph. assert (revEdge : (b,a,e)=(i,j,d) <-> (a,b,e)=(j,i,d)).
    { split; intro eq; inversion eq; reflexivity. }
    rewrite !in_app_iff, !endpoint_spec, ih, revEdge.
    unfold H.adj,put. simpl. tauto.
Qed.

Inductive Cursor := Ready | EdgesOf (i:nat) (tail:Out).
Definition want (rep:N.Lit) (d:bool) := if d then N.opp rep else rep.
Lemma sign : forall a s d, want (a,s) d=(a,xorb s d).
Proof. intros a s d. destruct s,d; reflexivity. Qed.
Section Stack.
Variable g:Edges.
Variable n:nat.
(* A successful prefix of the two nested loops. The next stack element is
   at the head. EdgesOf stores the unprocessed suffix of graph[y]. *)
Inductive Reach : list nat -> list nat -> Cursor -> H.Table -> Prop :=
| Begin : Reach (seq 0 n) [] Ready (fun _ => None)
| Known : forall xs x r v, Reach (x::xs) [] Ready r -> r x=Some v ->
    Reach xs [] Ready r
| Seed : forall xs x r, Reach (x::xs) [] Ready r -> r x=None ->
    Reach xs [x] Ready (H.record r x (x,false))
| Pop : forall xs stack y r, Reach xs (y::stack) Ready r ->
    Reach xs stack (EdgesOf y (graph g y)) r
| Finish : forall xs stack y r, Reach xs stack (EdgesOf y []) r ->
    Reach xs stack Ready r
| Existing : forall xs stack y z d rest r v,
    Reach xs stack (EdgesOf y ((z,d)::rest)) r ->
    r y=Some v -> r z=Some (want v d) ->
    Reach xs stack (EdgesOf y rest) r
| Push : forall xs stack y z d rest r v,
    Reach xs stack (EdgesOf y ((z,d)::rest)) r ->
    r y=Some v -> r z=None ->
    Reach xs (z::stack) (EdgesOf y rest) (H.record r z (want v d)).

Lemma recorded : forall r i v, H.record r i v i = Some v.
Proof. intros r i v. unfold H.record. destruct (Nat.eq_dec i i); congruence. Qed.
Lemma defined : forall xs s k r, Reach xs s k r ->
 forall i, i<n -> In i xs \/ exists v, r i=Some v.
Proof.
  intros xs s k r tr. induction tr as [|xs x r v tr ih bound|xs x r tr ih free|
    xs s y r tr ih|xs s y r tr ih|xs s y z d tail r v tr ih hi hj|
    xs s y z d tail r v tr ih hi free]; intros i small.
  - left. apply in_seq. split. apply Nat.le_0_l. exact small.
  - destruct (ih i small) as [[eq|mem]|old].
    + subst i. right. exists v. exact bound.
    + left. exact mem.
    + right. exact old.
  - destruct (ih i small) as [[eq|mem]|[a prior]].
    + subst i. right. exists (x,false). apply recorded.
    + left. exact mem.
    + right. exists a. exact (H.keeps _ _ _ free _ _ prior).
  - exact (ih i small).
  - exact (ih i small).
  - exact (ih i small).
  - destruct (ih i small) as [mem|[a prior]].
    + left. exact mem.
    + right. exists a. exact (H.keeps _ _ _ free _ _ prior).
Qed.
Definition Pending (k:Cursor) i j d :=
  match k with Ready => False | EdgesOf y rem => i=y /\ In (j,d) rem end.
Definition Occupied (active:nat) (r:H.Table) (s:list nat) :=
  forall i, In i s -> exists b, r i=Some (active,b).
Definition Current (active:nat) (r:H.Table) (k:Cursor) :=
  match k with Ready => True | EdgesOf y rem =>
    (exists b, r y=Some (active,b)) /\ incl rem (graph g y) end.
Definition Covered (r:H.Table) (seen:H.Marks) (s:list nat) (k:Cursor) :=
  forall i v j d, r i=Some v -> H.adj (put g) i j d ->
     seen i j \/ In i s \/ Pending k i j d.

Lemma advance : forall r seen s y z d tail,
  Covered r seen s (EdgesOf y ((z,d)::tail)) ->
  Covered r (H.add seen y z) s (EdgesOf y tail).
Proof.
  intros r seen s y z d tail cover i v j f ri arc.
  destruct (cover i v j f ri arc) as [prior|[waiting|[eq [head|rest]]]].
  - left. left. exact prior.
  - right. left. exact waiting.
  - inversion head. subst. left. right. auto.
  - right. right. split; assumption.
Qed.

Theorem stack_trace : forall xs s k r, Reach xs s k r ->
 exists active seen, H.trace (put g) active r seen /\
   Occupied active r s /\ Current active r k /\ Covered r seen s k.
Proof.
  intros xs s k r tr. induction tr as [|xs x r v tr ih bound|xs x r tr ih free|
    xs s y r tr ih|xs s y r tr ih|xs s y z d tail r v tr ih hi hj|
    xs s y z d tail r v tr ih hi free].
  - exists 0,(fun _ _ => False). split. constructor. split.
    + intros i no. contradiction.
    + split. exact I. intros i v j d no. discriminate no.
  - exact ih.
  - destruct ih as [a [seen [trace [occ [cur cover]]]]].
    exists x,seen. split.
    + apply (H.seed _ a _ _ _ trace free). intros i v j d ri arc.
      destruct (cover i v j d ri arc) as [old|[no|no]].
      exact old. contradiction. contradiction.
    + split.
      * intros i [eq|no]. subst i. exists false. apply recorded. contradiction.
      * split. exact I. intros i v j d ri arc.
        unfold H.record in ri. destruct (Nat.eq_dec i x) as [eq|ne].
        -- subst i. right. left. left. reflexivity.
        -- destruct (cover i v j d ri arc) as [old|[no|no]].
           left. exact old. contradiction. contradiction.
  - destruct ih as [a [seen [trace [occ [cur cover]]]]].
    exists a,seen. split. exact trace. split.
    + intros i mem. apply occ. right. exact mem.
    + split.
      * split. apply occ. left. reflexivity. apply incl_refl.
      * intros i v j d ri arc.
        destruct (cover i v j d ri arc) as [old|[[eq|mem]|no]].
        -- left. exact old.
        -- right. right. subst. split. reflexivity. apply graph_spec. exact arc.
        -- right. left. exact mem.
        -- contradiction.
  - destruct ih as [a [seen [trace [occ [cur cover]]]]].
    exists a,seen. split. exact trace. split. exact occ. split. exact I.
    intros i v j d ri arc. destruct (cover i v j d ri arc) as [old|[mem|[eq no]]].
    + left. exact old.
    + right. left. exact mem.
    + contradiction.
  - destruct ih as [a [seen [trace [occ [[[sign0 here] sub] cover]]]]].
    rewrite here in hi. injection hi. intro eq. subst v. rewrite sign in hj.
    assert (arc : H.adj (put g) y z d). { apply graph_spec. apply sub. left. reflexivity. }
    exists a,(H.add seen y z). split.
    + exact (H.agree _ _ _ _ _ _ _ _ trace here arc hj).
    + split. exact occ. split.
      * split. exists sign0. exact here. intros u h. apply sub. right. exact h.
      * exact (advance _ _ _ _ _ _ _ cover).
  - destruct ih as [a [seen [trace [occ [[[sign0 here] sub] cover]]]]].
    rewrite here in hi. injection hi. intro eq. subst v. rewrite sign.
    assert (arc : H.adj (put g) y z d). { apply graph_spec. apply sub. left. reflexivity. }
    exists a,(H.add seen y z). split.
    + exact (H.discover _ _ _ _ _ _ _ _ trace here arc free).
    + split.
      * intros i [eq|mem].
        -- subst i. exists (xorb sign0 d). apply recorded.
        -- destruct (occ i mem) as [b prior]. exists b. exact (H.keeps _ _ _ free _ _ prior).
      * split.
        -- split. exists sign0. exact (H.keeps _ _ _ free _ _ here).
           intros u h. apply sub. right. exact h.
        -- intros i v j f ri link. unfold H.record in ri.
           destruct (Nat.eq_dec i z) as [eq|ne].
           ++ right. left. left. symmetry. exact eq.
           ++ destruct (advance _ _ _ _ _ _ _ cover i v j f ri link) as [old|[mem|pending]].
              ** left. exact old.
              ** right. left. right. exact mem.
              ** right. right. exact pending.
Qed.
End Stack.

(* Dictionary insertions preserve the first occurrence. *)
Definition insertKey (acc:N.Row) (x:N.Lit) :=
  if in_dec N.eqLit x acc then acc else acc++[x].
Fixpoint gatherKeys (acc xs:N.Row) : N.Row :=
  match xs with [] => acc | x::tail => gatherKeys (insertKey acc x) tail end.
Lemma gather_app : forall xs ys acc,
  gatherKeys acc (xs++ys)=gatherKeys (gatherKeys acc xs) ys.
Proof.
  induction xs as [|x xs ih]; intros ys acc. reflexivity.
  simpl. apply ih.
Qed.
Lemma insert_end : forall xs x, N.unique (xs++[x]) = insertKey (N.unique xs) x.
Proof.
  intros xs x. unfold insertKey. destruct (in_dec N.eqLit x (N.unique xs)) as [yes|no].
  - apply (proj1 (N.unique_in xs x)) in yes. apply (proj1 (in_rev _ _)) in yes.
    unfold N.unique. rewrite rev_app_distr. simpl.
    destruct (in_dec N.eqLit x (rev xs)); [reflexivity|contradiction].
  - assert (miss: ~In x (rev xs)).
    { intro h. apply no. apply (proj2 (N.unique_in _ _)). apply (proj2 (in_rev _ _)). exact h. }
    unfold N.unique. rewrite rev_app_distr. simpl.
    destruct (in_dec N.eqLit x (rev xs)); [contradiction|reflexivity].
Qed.
Theorem dictionary : forall xs, gatherKeys [] xs = N.unique xs.
Proof.
  intro xs. induction xs using rev_ind. reflexivity.
  rewrite gather_app, IHxs, insert_end. reflexivity.
Qed.
Definition signed (r:H.Table) (z:N.Lit) :=
  if snd z then N.opp (H.total r (fst z)) else H.total r (fst z).
Fixpoint rows (r:H.Table) (f:N.Formula) : N.Formula :=
  match f with
  | [] => []
  | c::cs =>
      let row:=gatherKeys [] (map (signed r) c) in
      if existsb (N.opposite_present row) row then rows r cs else row::rows r cs
  end.
Lemma sign_row : forall r c,
   map (signed r) c = map (N.replace (H.total r)) c.
Proof.
  intros r c. apply map_ext. intros [i b]. unfold signed,N.replace,N.opp. simpl.
  destruct (H.total r i) as [j t]. simpl. destruct b,t; reflexivity.
Qed.
Theorem emitted : forall r f, rows r f = N.rewrite (H.total r) f.
Proof.
  intros r f. unfold N.rewrite. induction f as [|c cs ih]. reflexivity.
  cbn [rows map filter]. rewrite sign_row, dictionary, ih. unfold N.keep.
  destruct (existsb _ _); reflexivity.
Qed.
Definition domain (n:nat) (f:N.Formula) :=
  forall c x, In c f -> In x c -> fst x<n.
Theorem no_missing_lookup : forall g n f r, domain n f ->
  Reach g n [] [] Ready r -> forall c x, In c f -> In x c -> exists v, r (fst x)=Some v.
Proof.
  intros g n f r ok done c x mem hx.
  destruct (defined _ _ _ _ _ _ done _ (ok c x mem hx)) as [no|present].
  contradiction. exact present.
Qed.
Inductive Run (n:nat) (f:N.Formula) : N.Formula -> Prop :=
| Normal : forall bs ps g r, domain n f -> Collect f bs ps -> Build bs g ->
    Reach g n [] [] Ready r -> Run n f (rows r f)
| Conflict : forall bs ps g xs stack i j d rem r v w, domain n f ->
    Collect f bs ps -> Build bs g ->
    Reach g n xs stack (EdgesOf i ((j,d)::rem)) r ->
    r i=Some v -> r j=Some w -> w<>want v d -> Run n f [[]].
Print Assumptions pair_made.
Print Assumptions origins.
Print Assumptions graph_spec.
Print Assumptions stack_trace.
Print Assumptions dictionary.
Print Assumptions emitted.
Print Assumptions no_missing_lookup.
Module U := FallbackUnsat.
Theorem fallback : forall n w f g raw, Run n f g ->
    Forall2 (WitnessRef.encoded w) g raw ->
    U.Reply w raw NegativeApi.NativeAdapter ->
    U.Fallback w f NegativeApi.NativeAdapter.
Proof.
  intros n w f g raw run enc reply.
  destruct run as [bs ps graph0 r dom log built reached|
    bs ps graph0 xs stack i j d rem r vi vj dom log built reached here there diff].
  - destruct (stack_trace _ _ _ _ _ _ reached) as [a [seen [tr _]]].
    rewrite emitted in enc.
    exact (U.Rewritten w f NegativeApi.NativeAdapter (put graph0) a r seen raw
      (origins _ _ _ _ log built) tr enc reply).
  - destruct (stack_trace _ _ _ _ _ _ reached) as
        [a [seen [tr [_ [[[s root] sub] _]]]]].
    rewrite root in here. injection here. intro eq. subst vi. rewrite sign in diff.
    destruct vj as [b t]. assert (edge:H.adj (put graph0) i j d).
    { apply graph_spec. apply sub. left. reflexivity. }
    exact (U.Contradictory w f NegativeApi.NativeAdapter (put graph0) a r seen
      i j d s b t (origins _ _ _ _ log built) tr root edge there diff).
Qed.
Print Assumptions fallback.
End AdapterLink.

(* Composition, with physical width separate from declared variable count.
   These steps establish a simulation for the generated projections.
   There is no built-in Python, GCC or C++ semantics in this file. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module ProductionLink.
Module E := ExtendProof.
Module J := EngineLink.
Module S := NegativeSearch.
Module R := NegativeRank.
Module P := NegativeRepair.
Module A := NegativeApi.
Module B := FallbackUnsat.
Module F := NativeRewrite.
Module D := SourceDispatch.
Definition width (w:A.Build) :=
  match w with A.Unified64 => 64 | A.Unified128 => 128 | _ => 256 end.
Definition native (w:A.Build) :=
  match w with A.Unified64 | A.Unified128 => false | _ => true end.
Definition policy (w:A.Build) := if native w then D.Native else D.Unified.
Definition call := ExtendLink.Call ReduceLink.Exec.
Lemma call_ok : forall n cs q s d o, call n cs q s d o -> B.call n cs q s d o.
Proof. exact (ExtendLink.call_refines ReduceLink.Exec ReduceLink.refines). Qed.

Definition exit (cs:B.Rows) (s:E.State) :=
  (exists c, In c cs /\ forall i, fst c i=true -> E.Stored s i=snd c i) /\
  ((exists bits, R.Registered cs bits /\ forall i, bits i -> exists b, s i=Some b) \/
    R.Rank cs s []).
Lemma exit_ok : forall cs s, exit cs s -> B.end_check cs s.
Proof.
  intros cs s [[c [mem fail]] endcase]. split.
  - intros good. destruct (good c mem) as [i [active diff]].
    exact (diff (fail i active)).
  - exact endcase.
Qed.

Definition commit n cs q s t := P.Attempt cs (call n cs q) s true t.
Lemma commit_ok : forall n cs q s t, commit n cs q s t -> B.repaired n cs q s t.
Proof.
  intros n cs q s t.
  exact (MemoryLink.attempt_map cs (call n cs q) (B.call n cs q)
           (call_ok n cs q) s true t).
Qed.
Definition search n cs isNative q s last :=
  SearchLink.Run n (call n cs) (exit cs) (commit n cs) isNative 0 q s false last.
Lemma search_ok : forall n cs isNative q s last,
  search n cs isNative q s last -> B.Search n cs true q s last.
Proof.
  intros n cs isNative q s last trace.
  exact (SearchLink.negative_refines n (call n cs) (exit cs) (commit n cs)
    (B.call n cs) (B.end_check cs) (B.repaired n cs)
    (call_ok n cs) (exit_ok cs) (commit_ok n cs)
    isNative 0 q s last trace).
Qed.
Definition Engine w raw :=
  J.Exec ReduceLink.Exec ExtendLink.Units call search (width w) (native w)
     (J.code (native w)) raw [] NegativeExtend.blank.
Theorem engine_corresponds : forall w raw, B.Within (width w) raw ->
    Engine w raw -> B.SolveFalse (width w) raw.
Proof.
  intros w raw bound h.
  exact (J.solve_refines ReduceLink.Exec ExtendLink.Units call search (width w) (native w)
    (fun a q o => ReduceLink.refines (width w) a q o) ExtendLink.units_refine
    (call_ok (width w)) (fun cs => search_ok (width w) cs (native w))
    raw bound h).
Qed.
(* On an observed negative invocation the projected engine must supply its
   execution. A missing call or a true return cannot justify UNSAT. *)
Definition invoked w raw (seen:option bool) :=
  match seen with
  | Some false => Engine w raw
  | _ => True
  end.
Definition Service w f answer :=
  exists raw seen, PackingLink.Pack (width w) f raw /\
     ReturnLink.Public w seen answer /\ invoked w raw seen.
Lemma observer : forall w f, Service w f A.UNSAT ->
  exists raw, Forall2 (WitnessRef.encoded (width w)) f raw /\ B.Reply (width w) raw w.
Proof.
  intros w f [raw [seen [pack [path h]]]].
  destruct (ReturnLink.public_trace _ _ _ path) as [t [b [z [mem [run dec]]]]].
  pose proof (ReturnLink.public_unsat _ _ path) as origin. subst seen.
  exists raw. split. exact (PackingLink.packed _ _ _ pack).
  exists t,b,(Some false),z. split. exact mem. split. exact run.
  split. exact dec. apply B.Negative.
  exact (engine_corresponds w raw (PackingLink.bounded _ _ _ pack) h).
Qed.
Definition Backend (w:A.Build) (n:nat) (f:F.Formula) answer :=
  match w with
  | A.NativeAdapter => exists g, AdapterLink.Run n f g /\ Service A.NativeAdapter g answer
  | _ => Service w f answer
  end.
Lemma ordinary : forall w f, Service w f A.UNSAT -> B.Fallback (width w) f w.
Proof.
  intros w f h. destruct (observer w f h) as [raw [enc reply]].
  exact (B.Plain _ _ _ raw enc reply).
Qed.
Theorem backend_corresponds : forall w n f,
  Backend w n f A.UNSAT -> B.Fallback (width w) f w.
Proof.
  intros w n f h. destruct w.
  - exact (ordinary A.Unified64 f h).
  - exact (ordinary A.Unified128 f h).
  - exact (ordinary A.NativeFast f h).
  - destruct h as [g [repl run]]. destruct (observer _ _ run) as [raw [enc r]].
    exact (AdapterLink.fallback n (width A.NativeAdapter) f g raw repl enc r).
Qed.

Section Wrapper.
Variable w:A.Build.
Variable n cap:nat.
Variable f:F.Formula.
Variables enabled warm flag:bool.
Variable cpp:option (option A.Reply).
Variable py:option A.Reply.
Variable reply:A.Reply.
Variable start:D.log F.Formula.
Definition Declined :=
  fst (D.choose F.Formula A.Reply f n enabled cpp py start)=None.
Definition Returned :=
  exists finish,
  D.run F.Formula A.Reply f n (length f) cap enabled warm flag cpp py reply
    (D.source (policy w)) 0 None start =
  D.Returned F.Formula A.Reply (Some (Some A.UNSAT)) finish.
Definition Execution :=
  1<=n /\ n<=D.limit_for (policy w) /\ length f<=cap /\
  Declined /\ Backend w n f reply /\ Returned.
Theorem correspondence : Execution -> B.Fallback (width w) f w.
Proof.
  intros [lo [hi [count [decl [trace [finish answer]]]]]].
  destruct (D.answer_origin F.Formula A.Reply f n (length f) cap enabled warm flag
    cpp py reply (policy w) start (fun _ => conj lo (conj hi count))) as [ev eq].
  unfold Declined in decl. rewrite decl in eq.
  rewrite answer in eq. assert (e : reply = A.UNSAT) by congruence. rewrite e in trace.
  exact (backend_corresponds w n f trace).
Qed.
Theorem sound_after_decline : Execution -> ~F.sat f.
Proof.
  intros run [x model].
  exact (B.no_false_unsat (width w) f w (correspondence run) x model).
Qed.
End Wrapper.
Print Assumptions call_ok.
Print Assumptions commit_ok.
Print Assumptions search_ok.
Print Assumptions engine_corresponds.
Print Assumptions observer.
Print Assumptions backend_corresponds.
Print Assumptions correspondence.
Print Assumptions sound_after_decline.
End ProductionLink.

(* Concrete arc indices for one loader iteration and a negative solve result.
   A feasibility check on the wrapper graph. It says nothing about feasibility
   of an arbitrary input or any particular engine trace. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module WitnessPath.
Import ListNotations ReturnLink.
Definition number (p:PC) := match p with
  | L0 => 0 | L1 => 1 | L2 => 2 | L3 => 3 | L4 => 4 | L5 => 5
  | L6 => 6 | L7 => 7 | L8 => 8 | L9 => 9 | L10 => 10 | L11 => 11
  | L12 => 12 | L13 => 13 | L14 => 14 | L15 => 15 | L16 => 16 | L17 => 17
  | L18 => 18 | L19 => 19 | L20 => 20 | L21 => 21 | L22 => 22 | L23 => 23
  | L24 => 24 | L25 => 25 | L26 => 26 | L27 => 27 | L28 => 28 | L29 => 29
  | L30 => 30 | L31 => 31 | L32 => 32 | L33 => 33 | L34 => 34 | L35 => 35
  | L36 => 36 | L37 => 37 | L38 => 38 | L39 => 39 | L40 => 40 | L41 => 41
  | L42 => 42 | L43 => 43 | L44 => 44 | L45 => 45 | L46 => 46 | L47 => 47
  | L48 => 48 | L49 => 49 | L50 => 50 | L51 => 51 | L52 => 52 | L53 => 53
  | L54 => 54 | L55 => 55 | L56 => 56 | L57 => 57 | L58 => 58 | L59 => 59
  | L60 => 60 | L61 => 61 | L62 => 62 | L63 => 63 | L64 => 64 | L65 => 65
  | L66 => 66 | L67 => 67 | L68 => 68 | L69 => 69 | L70 => 70 | L71 => 71
  | L72 => 72 | L73 => 73 | L74 => 74 | L75 => 75 | L76 => 76 | L77 => 77
  | L78 => 78 | L79 => 79 | L80 => 80 | L81 => 81 | L82 => 82 | L83 => 83
  | L84 => 84 | L85 => 85 | L86 => 86 | L87 => 87 | L88 => 88 | L89 => 89
  | L90 => 90 | L91 => 91 | L92 => 92 | L93 => 93 | L94 => 94 | L95 => 95
  | L96 => 96 | L97 => 97 | L98 => 98 | L99 => 99 | L100 => 100 | L101 => 101
  | L102 => 102 | L103 => 103 | L104 => 104 | L105 => 105 | L106 => 106 | L107 => 107
  | L108 => 108 | L109 => 109 | L110 => 110 | L111 => 111 | L112 => 112 | L113 => 113
  | L114 => 114 | L115 => 115 | L116 => 116 | L117 => 117 | L118 => 118 | L119 => 119
  | L120 => 120 | L121 => 121 | L122 => 122 | L123 => 123 | L124 => 124 | L125 => 125
  | L126 => 126 | L127 => 127 | L128 => 128 | L129 => 129 | L130 => 130 | L131 => 131
  | L132 => 132 | L133 => 133 | L134 => 134 | L135 => 135 | L136 => 136 | L137 => 137
  | L138 => 138 | L139 => 139 | L140 => 140 | L141 => 141 | L142 => 142 | L143 => 143
  | L144 => 144 | L145 => 145 | L146 => 146 | L147 => 147 | L148 => 148 | L149 => 149
  | L150 => 150 | L151 => 151 | L152 => 152 | L153 => 153 | L154 => 154 | L155 => 155
  | L156 => 156 | L157 => 157 | L158 => 158 | L159 => 159 | L160 => 160 | L161 => 161
  | L162 => 162 | L163 => 163 | L164 => 164 | L165 => 165 | L166 => 166 | L167 => 167
  | L168 => 168 | L169 => 169 | L170 => 170 | L171 => 171 | L172 => 172 | L173 => 173
  | L174 => 174 | L175 => 175 | L176 => 176 | L177 => 177 | L178 => 178 | L179 => 179
  | L180 => 180 | L181 => 181 | L182 => 182 | L183 => 183 | L184 => 184 | L185 => 185
  | L186 => 186 | L187 => 187 | L188 => 188 | L189 => 189 | L190 => 190 | L191 => 191
  | L192 => 192 | L193 => 193 | L194 => 194 | L195 => 195 | L196 => 196 | L197 => 197
  | L198 => 198 | L199 => 199 | L200 => 200 | L201 => 201 | L202 => 202 | L203 => 203
  | L204 => 204 | L205 => 205 | L206 => 206 | L207 => 207 | L208 => 208 | L209 => 209
  | L210 => 210 | L211 => 211 | L212 => 212 | L213 => 213 | L214 => 214 | L215 => 215
  | L216 => 216 | L217 => 217 | L218 => 218 | L219 => 219 | L220 => 220 | L221 => 221
  | L222 => 222 | L223 => 223 | L224 => 224 | L225 => 225 | L226 => 226 | L227 => 227
  | L228 => 228 | L229 => 229 | L230 => 230 | L231 => 231 | L232 => 232 | L233 => 233
  | L234 => 234 | L235 => 235 | L236 => 236 | L237 => 237 | L238 => 238 | L239 => 239
  | L240 => 240 | L241 => 241 | L242 => 242 | L243 => 243 | L244 => 244 | L245 => 245
  | L246 => 246 | L247 => 247 | L248 => 248 | L249 => 249 | L250 => 250 | L251 => 251
  | L252 => 252 | L253 => 253 | L254 => 254 | L255 => 255 | L256 => 256 | L257 => 257
  | L258 => 258 | L259 => 259 end.
Definition address (n:nat) := match n with
  | 0 => L0 | 1 => L1 | 2 => L2 | 3 => L3 | 4 => L4 | 5 => L5
  | 6 => L6 | 7 => L7 | 8 => L8 | 9 => L9 | 10 => L10 | 11 => L11
  | 12 => L12 | 13 => L13 | 14 => L14 | 15 => L15 | 16 => L16 | 17 => L17
  | 18 => L18 | 19 => L19 | 20 => L20 | 21 => L21 | 22 => L22 | 23 => L23
  | 24 => L24 | 25 => L25 | 26 => L26 | 27 => L27 | 28 => L28 | 29 => L29
  | 30 => L30 | 31 => L31 | 32 => L32 | 33 => L33 | 34 => L34 | 35 => L35
  | 36 => L36 | 37 => L37 | 38 => L38 | 39 => L39 | 40 => L40 | 41 => L41
  | 42 => L42 | 43 => L43 | 44 => L44 | 45 => L45 | 46 => L46 | 47 => L47
  | 48 => L48 | 49 => L49 | 50 => L50 | 51 => L51 | 52 => L52 | 53 => L53
  | 54 => L54 | 55 => L55 | 56 => L56 | 57 => L57 | 58 => L58 | 59 => L59
  | 60 => L60 | 61 => L61 | 62 => L62 | 63 => L63 | 64 => L64 | 65 => L65
  | 66 => L66 | 67 => L67 | 68 => L68 | 69 => L69 | 70 => L70 | 71 => L71
  | 72 => L72 | 73 => L73 | 74 => L74 | 75 => L75 | 76 => L76 | 77 => L77
  | 78 => L78 | 79 => L79 | 80 => L80 | 81 => L81 | 82 => L82 | 83 => L83
  | 84 => L84 | 85 => L85 | 86 => L86 | 87 => L87 | 88 => L88 | 89 => L89
  | 90 => L90 | 91 => L91 | 92 => L92 | 93 => L93 | 94 => L94 | 95 => L95
  | 96 => L96 | 97 => L97 | 98 => L98 | 99 => L99 | 100 => L100 | 101 => L101
  | 102 => L102 | 103 => L103 | 104 => L104 | 105 => L105 | 106 => L106 | 107 => L107
  | 108 => L108 | 109 => L109 | 110 => L110 | 111 => L111 | 112 => L112 | 113 => L113
  | 114 => L114 | 115 => L115 | 116 => L116 | 117 => L117 | 118 => L118 | 119 => L119
  | 120 => L120 | 121 => L121 | 122 => L122 | 123 => L123 | 124 => L124 | 125 => L125
  | 126 => L126 | 127 => L127 | 128 => L128 | 129 => L129 | 130 => L130 | 131 => L131
  | 132 => L132 | 133 => L133 | 134 => L134 | 135 => L135 | 136 => L136 | 137 => L137
  | 138 => L138 | 139 => L139 | 140 => L140 | 141 => L141 | 142 => L142 | 143 => L143
  | 144 => L144 | 145 => L145 | 146 => L146 | 147 => L147 | 148 => L148 | 149 => L149
  | 150 => L150 | 151 => L151 | 152 => L152 | 153 => L153 | 154 => L154 | 155 => L155
  | 156 => L156 | 157 => L157 | 158 => L158 | 159 => L159 | 160 => L160 | 161 => L161
  | 162 => L162 | 163 => L163 | 164 => L164 | 165 => L165 | 166 => L166 | 167 => L167
  | 168 => L168 | 169 => L169 | 170 => L170 | 171 => L171 | 172 => L172 | 173 => L173
  | 174 => L174 | 175 => L175 | 176 => L176 | 177 => L177 | 178 => L178 | 179 => L179
  | 180 => L180 | 181 => L181 | 182 => L182 | 183 => L183 | 184 => L184 | 185 => L185
  | 186 => L186 | 187 => L187 | 188 => L188 | 189 => L189 | 190 => L190 | 191 => L191
  | 192 => L192 | 193 => L193 | 194 => L194 | 195 => L195 | 196 => L196 | 197 => L197
  | 198 => L198 | 199 => L199 | 200 => L200 | 201 => L201 | 202 => L202 | 203 => L203
  | 204 => L204 | 205 => L205 | 206 => L206 | 207 => L207 | 208 => L208 | 209 => L209
  | 210 => L210 | 211 => L211 | 212 => L212 | 213 => L213 | 214 => L214 | 215 => L215
  | 216 => L216 | 217 => L217 | 218 => L218 | 219 => L219 | 220 => L220 | 221 => L221
  | 222 => L222 | 223 => L223 | 224 => L224 | 225 => L225 | 226 => L226 | 227 => L227
  | 228 => L228 | 229 => L229 | 230 => L230 | 231 => L231 | 232 => L232 | 233 => L233
  | 234 => L234 | 235 => L235 | 236 => L236 | 237 => L237 | 238 => L238 | 239 => L239
  | 240 => L240 | 241 => L241 | 242 => L242 | 243 => L243 | 244 => L244 | 245 => L245
  | 246 => L246 | 247 => L247 | 248 => L248 | 249 => L249 | 250 => L250 | 251 => L251
  | 252 => L252 | 253 => L253 | 254 => L254 | 255 => L255 | 256 => L256 | 257 => L257
  | 258 => L258 | 259 => L259 | _ => L0 end.

Lemma address_number : forall i, address (number i) = i.
Proof. intros []; reflexivity. Qed.
Lemma same_pc : forall i j, Nat.eqb (number i) (number j) = true -> i=j.
Proof.
  intros i j same. apply Nat.eqb_eq in same.
  rewrite <- (address_number i), <- (address_number j), same. reflexivity.
Qed.

(* The path uses exactly one solve and both tests of the returned false
   bit. Unneeded instructions fail closed. *)
Definition tick (op:Op) (r:Registers) : option Registers :=
  match op with
  | Silent => Some r
  | Call => Some (Reg (Some false) (temporary r) (result r))
  | Branch false => match status r with Some false => Some r | _ => None end
  | Write O => Some (Reg (status r) (Some (Nonnegative 0)) (result r))
  | Copy => Some (Reg (status r) (temporary r) (temporary r))
  | _ => None
  end.
Lemma tick_step : forall op r r', tick op r = Some r' -> Step false r op r'.
Proof.
  intros op [s t z] a. destruct op as [| |[|]|[|n]| |]; simpl.
  all: try solve [intro eq; inversion eq; subst; constructor].
  all: try discriminate.
  destruct s as [[|]|]; intro h; inversion h; subst; constructor.
Qed.
Fixpoint follow (g:Graph) (route:list nat) (i:PC) (r:Registers) : option (PC * Registers) :=
  match route with
  | [] => Some (i,r)
  | k::rest => match nth_error (edges g) k with
    | None => None
    | Some e =>
      if Nat.eqb (number (src e)) (number i) then
        match tick (ins e) r with
        | Some a => follow g rest (dst e) a
        | None => None
        end
      else None
    end
  end.
Lemma follow_reaches : forall w route i r j a, Reach w false i r ->
   follow (code w) route i r = Some (j,a) -> Reach w false j a.
Proof.
  intros w route. induction route as [|k rest ih]; intros i r j a start ok.
  - simpl in ok. inversion ok; subst. exact start.
  - simpl in ok.
    destruct (nth_error (edges (code w)) k) as [e|] eqn:he; [|discriminate].
    destruct (Nat.eqb (number (src e)) (number i)) eqn:same; [|discriminate].
    apply same_pc in same. subst i.
    destruct (tick (ins e) r) as [u|] eqn:ht; [|discriminate].
    refine (ih (dst e) u j a _ ok).
    exact (Take w false e r u (nth_error_In _ _ he) start (tick_step _ _ _ ht)).
Qed.
Definition route (w:A.Build) := match w with
| A.Unified64 => [0;1;2;3;4;5;6;7;8;9;10;11;12;14;15;16;17;18;19;21;22;24;27;28;29;30;31;32;33;34;35;36;37;38;39;40;41;42;43;44;45;46;94;95;47;48;49;50;51;52;53;54;55;56;57;58;59;60;61;62;63;77;78;79;82;83;85;88;89;90;91;92;93;94;96;97;98;99;101;116;117;118;119;121;124;125;126;127;128;129;130;131;132;134;181;182;183;185;189;190;191;192]
| A.Unified128 => [0;1;2;3;4;5;6;7;8;9;10;11;12;14;15;16;17;18;19;21;22;24;27;28;29;30;31;32;33;34;35;36;37;38;39;40;41;42;43;44;45;46;114;115;47;48;49;50;51;52;53;54;55;56;57;58;59;60;61;62;63;64;65;66;67;68;69;70;71;72;73;74;75;76;77;78;79;80;81;82;83;97;98;99;102;103;105;108;109;110;111;112;113;114;116;117;118;119;121;136;137;138;139;141;144;145;146;147;148;149;150;151;152;153;154;155;156;158;205;206;207;209;213;214;215;216]
| A.NativeFast | A.NativeAdapter => [0;1;2;3;4;5;6;7;8;9;10;11;12;13;14;15;17;18;19;20;21;22;24;25;27;30;31;32;33;34;35;36;37;38;39;40;41;42;43;44;45;46;47;48;49;50;51;52;124;125;53;54;55;56;57;58;59;60;61;62;63;64;65;66;67;68;69;70;71;72;73;74;75;91;92;93;96;97;98;99;100;101;102;103;104;105;106;107;109;112;113;114;115;116;117;118;119;120;121;122;123;124;126;127;128;129;130;131;132;134;138;139;140;141;142;143;144;145;146;147;148;149;150;151;153;167;168;169;170;172;175;176;177;178;179;180;182;229;230;231;233;237;238;239;240]
end.
Definition exit_pc (w:A.Build) := match w with
| A.Unified64 => L181
| A.Unified128 => L205
| A.NativeFast | A.NativeAdapter => L228
end.

Definition done := Reg (Some false) (Some (Nonnegative 0)) (Some (Nonnegative 0)).
Lemma computed : forall w, follow (code w) (route w) (entry (code w)) empty =
    Some (exit_pc w,done).
Proof. intros []; reflexivity. Qed.
Theorem unsat_reachable : forall w, Public w (Some false) A.UNSAT.
Proof.
  intro w. pose proof (follow_reaches w _ _ _ _ _ (Begin w false) (computed w)) as reached.
  assert (final: In (exit_pc w) (returns (code w))).
  { destruct w; simpl; auto. }
  pose proof (Returned w false (exit_pc w) done (Nonnegative 0) reached final eq_refl) as r.
  destruct w; exact r.
Qed.
Print Assumptions tick_step.
Print Assumptions follow_reaches.
Print Assumptions computed.
Print Assumptions unsat_reachable.
End WitnessPath.

(* Nonempty witness for the Native Adapter route on the three-unit example.
   The one positive triple writes three pad records and emits no pair. *)
Require Import Coq.Lists.List.
Import ListNotations.
Module WitnessAdapter.
Module A := AdapterLink.
Definition sample : NativeRewrite.Formula :=
  [[(0,true)];[(1,true)];[(2,true)];[(0,false);(1,false);(2,false)]].
Theorem unchanged : AdapterLink.Run 3 sample sample.
Proof.
  assert (inside:A.domain 3 sample).
  { intros c x h e. simpl in h.
    destruct h as [h|[h|[h|[h|no]]]]; try contradiction;
    subst c; simpl in e;
    repeat match goal with
    | pair : _ = x |- _ => subst x; simpl; repeat constructor
    | choice : _ \/ _ |- _ => destruct choice
    | empty : False |- _ => contradiction
    end. }
  set (c:=([(0,false);(1,false);(2,false)] : NativeRewrite.Row)).
  assert (mem:In c sample). { right. right. right. left. reflexivity. }
  pose proof (A.Remember sample _ _ c (0,false) (A.Start sample)
     mem eq_refl (or_introl eq_refl)) as p0.
  pose proof (A.Remember sample _ _ c (1,false) p0
     mem eq_refl (or_intror (or_introl eq_refl))) as p1.
  pose proof (A.Remember sample _ _ c (2,false) p1
     mem eq_refl (or_intror (or_intror (or_introl eq_refl)))) as p2.
  pose proof (A.Begin [] 3) as init.
  pose proof (A.Seed [] 3 [1;2] 0 _ init eq_refl) as s0.
  pose proof (A.Pop [] 3 _ [] 0 _ s0) as y0.
  pose proof (A.Finish [] 3 _ [] 0 _ y0) as t0.
  pose proof (A.Seed [] 3 [2] 1 _ t0 eq_refl) as s1.
  pose proof (A.Pop [] 3 _ [] 1 _ s1) as y1.
  pose proof (A.Finish [] 3 _ [] 1 _ y1) as t1.
  pose proof (A.Seed [] 3 [] 2 _ t1 eq_refl) as s2.
  pose proof (A.Pop [] 3 _ [] 2 _ s2) as y2.
  pose proof (A.Finish [] 3 _ [] 2 _ y2) as t2.
  exact (A.Normal 3 sample [] _ [] _ inside p2 (A.InitGraph []) t2).
Qed.
Print Assumptions unchanged.
End WitnessAdapter.

(* Concrete representation of the four-row execution witness. *)
Require Import Coq.Arith.PeanoNat Coq.Lists.List Coq.Bool.Bool.
Import ListNotations.
Module WitnessPacked.
Module A := NegativeApi.
Module P := PackingLink.
Module W := WitnessRef.
Module L := ProductionLink.
Module V := WitnessAdapter.
Definition limbs (w:A.Build) :=
  match w with A.Unified64 => 1 | A.Unified128 => 2 | _ => 4 end.
Definition fast (w:A.Build) :=
  match w with A.NativeFast => true | _ => false end.

Lemma fields : forall n i a, W.encoded n [(i,true)] a ->
  (forall t, fst a t=true -> t<n) ->
  (forall t, fst a t=Nat.eqb t i) /\ snd a i=true.
Proof.
  intros n i a enc bound.
  destruct (proj1 (enc i true) (or_introl eq_refl)) as [_ [hit sign]].
  split; [|exact sign]. intro t.
  destruct (Nat.eq_dec t i) as [e|ne].
  - subst t. rewrite Nat.eqb_refl. exact hit.
  - rewrite (proj2 (Nat.eqb_neq _ _) ne).
    destruct (fst a t) eqn:bit; [|reflexivity].
    pose proof (proj2 (enc t (snd a t)) (conj (bound t bit) (conj bit eq_refl))) as seen.
    destruct seen as [e|abs]. exfalso. apply ne. inversion e. reflexivity. destruct abs.
Qed.

Lemma three : forall n d, W.encoded n [(0,false);(1,false);(2,false)] d ->
  (forall t, fst d t=true -> t<n) ->
  (forall t, fst d t=Nat.ltb t 3) /\
  snd d 0=false /\ snd d 1=false /\ snd d 2=false.
Proof.
  intros n d enc bound.
  destruct (proj1 (enc 0 false) (or_introl eq_refl)) as [_ [a x]].
  destruct (proj1 (enc 1 false) (or_intror (or_introl eq_refl))) as [_ [b y]].
  destruct (proj1 (enc 2 false) (or_intror (or_intror (or_introl eq_refl)))) as [_ [c z]].
  split; [|exact (conj x (conj y z))].
  intros [|[|[|t]]]. exact a. exact b. exact c.
  destruct (fst d (S (S (S t)))) eqn:bit; [|reflexivity].
  pose proof (proj2 (enc _ (snd d (S (S (S t)))))
    (conj (bound _ bit) (conj bit eq_refl))) as seen.
  destruct seen as [h|[h|[h|h]]]; [discriminate h|discriminate h|discriminate h|destruct h].
Qed.

Lemma split_row : forall n x xs a ys, Forall2 (W.encoded n) (x::xs) (a::ys) ->
  W.encoded n x a /\ Forall2 (W.encoded n) xs ys.
Proof. intros n x xs a ys run. inversion run; subst. split; assumption. Qed.

Lemma normalized : forall n, 2<n -> Forall (P.Normal n) V.sample.
Proof.
  intros n h.
  assert (h1:1<n). { exact (Nat.lt_trans _ _ _ (Nat.lt_succ_diag_r 1) h). }
  assert (h0:0<n). { exact (Nat.lt_trans _ _ _ (Nat.lt_succ_diag_r 0) h1). }
  unfold V.sample, P.Normal, P.Bound.
  repeat constructor; simpl; try assumption; intuition discriminate.
Qed.

Theorem sample_pack : forall w, exists a b c d,
  P.Pack (L.width w) V.sample [a;b;c;d] /\
  (forall i, fst a i = Nat.eqb i 0) /\ snd a 0=true /\
  (forall i, fst b i = Nat.eqb i 1) /\ snd b 1=true /\
  (forall i, fst c i = Nat.eqb i 2) /\ snd c 2=true /\
  (forall i, fst d i = Nat.ltb i 3) /\ snd d 0=false /\ snd d 1=false /\ snd d 2=false.
Proof.
  intro w.
  set (k:=limbs w).
  set (m:=P.fill 64 k (fast w) P.clear 0 V.sample).
  set (a:=P.load 64 k m 0).
  set (b:=P.load 64 k m 1).
  set (c:=P.load 64 k m 2).
  set (d:=P.load 64 k m 3).
  assert (pack:P.Pack (L.width w) V.sample [a;b;c;d]).
  { exists k,(fast w). split.
    - unfold k. destruct w; simpl; auto.
    - split.
      + unfold k. destruct w; apply Nat.le_refl.
      + split. apply normalized. apply Nat.ltb_lt. destruct w; reflexivity.
        reflexivity. }
  exists a,b,c,d. split. exact pack.
  pose proof (P.packed _ _ _ pack) as enc.
  pose proof (P.bounded _ _ _ pack) as bound.
  unfold V.sample in enc.
  destruct (split_row _ _ _ _ _ enc) as [ea rest].
  destruct (split_row _ _ _ _ _ rest) as [eb tail].
  destruct (split_row _ _ _ _ _ tail) as [ec last].
  destruct (split_row _ _ _ _ _ last) as [ed _].
  destruct (fields _ _ _ ea (bound a (or_introl eq_refl))) as [ma sa].
  destruct (fields _ _ _ eb (bound b (or_intror (or_introl eq_refl)))) as [mb sb].
  destruct (fields _ _ _ ec (bound c (or_intror (or_intror (or_introl eq_refl))))) as [mc sc].
  refine (conj ma (conj sa (conj mb (conj sb (conj mc (conj sc _)))))).
  apply (three _ _ ed). apply bound. right. right. right. left. reflexivity.
Qed.
Print Assumptions sample_pack.
End WitnessPacked.

(* Positive construction of a negative trace for three units and one triple. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module WitnessReg.
Module L := ExtendLink.
Module X := NegativeExtend.
Definition start := L.canonical X.blank.
Definition after a b c := L.add_unit (L.add_unit (L.add_unit start a) b) c.
Lemma fresh : forall a c cs z i, (forall j, fst c j = Nat.eqb j i) ->
  L.k a i=false -> L.UnitLoop cs (L.add_unit a c) z -> L.UnitLoop (c::cs) a z.
Proof.
  intros a c cs z i bits f next. apply L.Assign.
  - apply (L.Inc _ i). rewrite bits. apply Nat.eqb_refl.
    apply L.Zero. intros [j h]. unfold L.clear in h.
    rewrite bits in h. destruct (Nat.eqb j i); discriminate.
  - intros [j h]. unfold L.met in h. rewrite bits in h.
    apply andb_true_iff in h. destruct h as [hit ji].
    apply Nat.eqb_eq in ji. subst j. rewrite f,andb_false_r in hit. discriminate.
  - intros [j h]. unfold L.occupied in h. rewrite bits in h.
    apply andb_true_iff in h. destruct h as [hit ji].
    apply Nat.eqb_eq in ji. subst j. congruence.
  - exact next.
Qed.
Section Example.
Variables a b c d:X.Clause.
Hypothesis am:forall i,fst a i=Nat.eqb i 0.
Hypothesis bm:forall i,fst b i=Nat.eqb i 1.
Hypothesis cm:forall i,fst c i=Nat.eqb i 2.
Hypothesis dm:forall i,fst d i=Nat.ltb i 3.
Hypothesis av:snd a 0=true.
Hypothesis bv:snd b 1=true.
Hypothesis cv:snd c 2=true.
Hypothesis d0:snd d 0=false.
Hypothesis d1:snd d 1=false.
Hypothesis d2:snd d 2=false.
Lemma units : L.Units [a;b;c;d] (Some (L.ghost (after a b c))).
Proof.
  exists (Some (after a b c)). split; [|reflexivity].
  apply (fresh _ _ _ _ 0 am). reflexivity.
  apply (fresh _ _ _ _ 1 bm). change (fst a 1=false). rewrite am. reflexivity.
  apply (fresh _ _ _ _ 2 cm). change (orb (fst a 2) (fst b 2)=false).
    rewrite am,bm. reflexivity.
  apply (L.Multiple _ _ _ 1). 
  - apply (L.Inc _ 0). rewrite dm. reflexivity.
    apply (L.Inc _ 1). unfold L.clear. rewrite dm. reflexivity.
    apply (L.Inc _ 2). unfold L.clear. rewrite dm. reflexivity.
    apply L.Zero. intros [j h]. unfold L.clear in h.
    rewrite dm in h. destruct j as [|[|[|j]]]; discriminate.
  - constructor.
Qed.
Definition mem :=
  L.append (L.append (L.append (L.append (L.append (L.append
      (fun _=>[]) 0 (snd a 0) a) 1 (snd b 1) b) 2 (snd c 2) c)
      0 (snd d 0) d) 1 (snd d 1) d) 2 (snd d 2) d.
Lemma load : L.Load [a;b;c;d] mem.
Proof.
  unfold mem.
  eapply (L.Add [a;b;c] d [0;1;2]).
  - eapply (L.Add [a;b] c [2]).
    + eapply (L.Add [a] b [1]).
      * eapply (L.Add [] a [0]). constructor. constructor. constructor.
      * constructor. constructor.
    + constructor. constructor.
  - constructor. constructor. constructor. constructor.
Qed.
Lemma known : forall i, L.k (after a b c) i=Nat.ltb i 3.
Proof.
  intros i. change (orb (orb (fst a i) (fst b i)) (fst c i)=Nat.ltb i 3).
  rewrite am,bm,cm. destruct i as [|[|[|i]]]; reflexivity.
Qed.
Lemma stored : forall i, L.v (after a b c) i=false.
Proof.
  intros i. change (orb (orb (andb (fst a i) (negb (snd a i)))
            (andb (fst b i) (negb (snd b i)))) (andb (fst c i) (negb (snd c i)))=false).
  rewrite am,bm,cm. destruct i as [|[|[|i]]].
  - rewrite av. reflexivity.
  - rewrite bv. reflexivity.
  - rewrite cv. reflexivity.
  - reflexivity.
Qed.
Lemma bad : L.Iteration mem start (after a b c) None.
Proof.
  split.
  - intros [i h]. unfold L.clash in h. change (L.k start i) with false in h.
    rewrite andb_false_r in h. discriminate.
  - apply (L.Failed _ _ _ 0). unfold L.work. rewrite known. reflexivity.
    assert (hit : L.bucket mem 0 (L.join start (after a b c))=[d]).
    { unfold L.bucket. change (L.v (L.join start (after a b c)) 0) with
        (andb (L.v (after a b c) 0) (L.k (after a b c) 0)).
      rewrite stored. unfold mem. rewrite av,bv,cv,d0,d1,d2. reflexivity. }
    rewrite hit. apply L.EmptyRem.
    + intros [i h]. unfold L.satisfied in h.
      change (L.v (L.join start (after a b c)) i) with
        (andb (L.v (after a b c) i) (L.k (after a b c) i)) in h.
      rewrite stored,dm in h. destruct i as [|[|[|i]]].
      * rewrite d0 in h. discriminate.
      * rewrite d1 in h. discriminate.
      * rewrite d2 in h. discriminate.
      * apply andb_true_iff in h. destruct h as [h _].
        apply andb_true_iff in h. destruct h as [_ h]. discriminate.
    + intros [i h]. unfold L.rest in h.
      change (L.k (L.join start (after a b c)) i) with (L.k (after a b c) i) in h.
      rewrite known,dm in h. destruct (i <? 3); discriminate.
Qed.
End Example.
Print Assumptions units.
Print Assumptions bad.
End WitnessReg.

(* An inhabited Execution in each build and for either supplied decline.
   No theorem about the semantics of the real certifier is used here. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module WitnessRun.
Module L := ExtendLink.
Module X := NegativeExtend.
Module A := NegativeApi.
Module P := ProductionLink.
Module V := WitnessAdapter.
Module T := WitnessReg.
Module J := EngineLink.
Lemma written : forall a b c, L.exact_bits (T.after a b c).
Proof.
  intros a b c. unfold T.after.
  pose proof (proj2 (proj2 (L.unit_bits _ a (L.represented X.blank)))) as p.
  pose proof (proj2 (proj2 (L.unit_bits _ b p))) as q.
  exact (proj2 (proj2 (L.unit_bits _ c q))).
Qed.
Lemma one_call : forall w, P.Service w V.sample A.UNSAT.
Proof.
  intro w.
  destruct (WitnessPacked.sample_pack w) as
    [a [b [c [d [packing [am [av [bm [bv [cm [cv [dm [d0 [d1 d2]]]]]]]]]]]]]].
  exists [a;b;c;d],(Some false). split. exact packing.
  split. exact (WitnessPath.unsat_reachable w).
  change (P.Engine w [a;b;c;d]).
  unfold P.Engine.
  assert (op:J.code (P.native w) =
    J.Derive::J.UnitLoop::J.TryAlgebra::J.Initialize::
       (if P.native w then [J.PairLoop;J.TailCall] else [J.TailCall])).
  { destruct w; reflexivity. }
  rewrite op. cbn [J.Exec].
  exists [a;b;c;d],(@nil (ExtendProof.Word * bool)). split. apply MemoryLink.Begin.
  exists (Some (L.ghost (T.after a b c))). split.
  - exact (T.units a b c d am bm cm dm).
  - left. split. reflexivity. exists None. split; [|exact I].
    exists (T.mem a b c d),T.start,(T.after a b c),None.
    split. exact (T.load a b c d).
    split. apply L.represented.
    split. apply L.as_request. apply written.
    split. apply L.DrainExit. exact (T.bad a b c d am bm cm dm av bv cv d0 d1 d2).
    repeat split; reflexivity.
Qed.
Definition declared (w:A.Build) := match w with A.Unified128=>65 | _=>3 end.
Definition rewrite_flag (w:A.Build) :=
  match w with A.NativeAdapter=>true | _=>false end.
Lemma sample_backend : forall w, P.Backend w (declared w) V.sample A.UNSAT.
Proof.
  intros w. destruct w.
  exact (one_call A.Unified64).
  exact (one_call A.Unified128).
  exact (one_call A.NativeFast).
  exists V.sample. split. exact V.unchanged. apply one_call.
Qed.
(* The row bound is a parameter. Its production specialization is 100000. *)
Theorem inhabited : forall w enable cap, 4<=cap ->
    P.Execution w (declared w) cap V.sample enable false (rewrite_flag w)
                (Some None) None A.UNSAT [].
Proof.
  intros w enable cap enough. split.
  - apply Nat.leb_le. destruct w; reflexivity.
  - split. apply Nat.leb_le. destruct w; reflexivity.
    split. exact enough.
    split. destruct enable; reflexivity.
    split. apply sample_backend.
    unfold P.Returned.
    assert (bounds:1<=declared w /\ declared w<=SourceDispatch.limit_for (P.policy w) /\ 4<=cap).
    { split. apply Nat.leb_le. destruct w; reflexivity.
      split. apply Nat.leb_le. destruct w; reflexivity. exact enough. }
    destruct (SourceDispatch.answer_origin NativeRewrite.Formula A.Reply V.sample
      (declared w) 4 cap enable false (rewrite_flag w) (Some None) None A.UNSAT
      (P.policy w) [] (fun _ => bounds)) as [log eq].
    exists log. destruct enable; exact eq.
Qed.
Corollary through_model : forall w,
    FallbackUnsat.Fallback (P.width w) V.sample w.
Proof.
  intro w.
  exact (P.correspondence w (declared w) 4 V.sample false false (rewrite_flag w)
           (Some None) None A.UNSAT [] (inhabited w false 4 (Nat.le_refl 4))).
Qed.
Print Assumptions one_call.
Print Assumptions inhabited.
Print Assumptions through_model.
End WitnessRun.

(* Bytecode semantics for the normal decline slice of the public solve methods. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module ByteBridge.
Module A := NegativeApi.
Module F := NativeRewrite.
Module P := ProductionLink.
Module D := SourceDispatch.
Definition cap : nat := (10 * 10) * ((10 * 10) * 10).
Local Opaque cap.
Definition select (na flag:bool) (n:nat) :=
  if na then if flag then A.NativeAdapter else A.NativeFast
  else if Nat.ltb 64 n then A.Unified128 else A.Unified64.
Inductive LocalName := SelfVar | CountVar | RowsVar | TraceVar | AnswerVar | TimerVar.
Inductive Method := CheckMethod | Solve | Verify | NewUnified | NewNative | Clock.
Inductive Attr := ToChecker | ToCertified | ToOriginal | ToSolve | ToRewrite.
Inductive Op :=
  | Resume | Read (k:LocalName) | Save (k:LocalName)
  | Field (a:Attr) | WriteOriginal | Global (fn:Method)
  | Constant (n:nat) | IfPresent (skip:nat)
  | TraceKeyword | Call (argc:nat) | Drop | Return.
(* Generated prefix through the first RETURN_VALUE. Jumps skip a count
   of decoded instructions, excluding inline cache words. *)
Definition unifiedBytecode : list Op :=
  [Resume; Read SelfVar; Field ToChecker; Field ToCertified;
   Read CountVar; Read RowsVar; Call 2; Save AnswerVar;
   Read AnswerVar; IfPresent 22; Global Verify; Read CountVar;
   Read RowsVar; Constant 128; Call 3; Drop;
   Read SelfVar; Field ToOriginal; IfPresent 4; Global NewUnified;
   Call 0; Read SelfVar; WriteOriginal; Read SelfVar;
   Field ToOriginal; Field ToSolve; Read CountVar; Read RowsVar;
   Read TraceVar; TraceKeyword; Call 3; Return].
Definition nativeBytecode : list Op :=
  [Resume; Global Clock; Call 0; Save TimerVar;
   Read SelfVar; Field ToChecker; Field ToCertified; Read CountVar;
   Read RowsVar; Call 2; Save AnswerVar; Read AnswerVar;
   IfPresent 22; Global Verify; Read CountVar; Read RowsVar;
   Constant 256; Call 3; Drop; Read SelfVar;
   Field ToOriginal; IfPresent 6; Global NewNative; Read SelfVar;
   Field ToRewrite; Call 1; Read SelfVar; WriteOriginal;
   Read SelfVar; Field ToOriginal; Field ToSolve; Read CountVar;
   Read RowsVar; Call 2; Return].
Inductive Object :=
  | NullSlot | PyNone | EmptyLocal | Self | Checker | Stamp
  | Func (fn:Method) | Count (n:nat) | Input (f:F.Formula)
  | Switch (b:bool) | Instance (na rewrite:bool) | Answer (r:A.Reply).
Inductive Event :=
  | Decline (n:nat) (f:F.Formula)
  | Validate (n:nat) (f:F.Formula) (limit:nat)
  | Invoke (w:A.Build) (n:nat) (f:F.Formula) (trace:bool) (result:A.Reply).
Record Frame := frame {
  stack:list Object; saved:Object; timer:Object; cached:Object;
  keyword:bool; history:list Event }.
Definition move s xs := frame xs (saved s) (timer s) (cached s) (keyword s) (history s).
Definition after s xs es := frame xs (saved s) (timer s) (cached s) false es.
Section Machine.
Variable na:bool.
Variable n:nat.
Variable rows:F.Formula.
Variable flag:bool.
Variable response:A.Reply.
Definition local s i :=
  match i with
  | SelfVar => Self | CountVar => Count n | RowsVar => Input rows
  | TraceVar => Switch flag | AnswerVar => saved s | TimerVar => timer s
  end.
Definition read_attr s a x xs :=
  match a,x with
  | ToChecker,Self => Some (move s (Checker::xs))
  | ToCertified,Checker => Some (move s (Checker::Func CheckMethod::xs))
  | ToOriginal,Self => Some (move s (cached s::xs))
  | ToSolve,Instance b r => Some (move s (Instance b r::Func Solve::xs))
  | ToRewrite,Self => Some (move s (Switch flag::xs))
  | _,_ => None
  end.
Definition finish s b rew m f trace xs :=
  Some (after s (Answer response::xs)
       (Invoke (select b rew m) m f trace response::history s)).
(* The top of the value stack comes first. Global calls use NULL and a
   function. Unbound method calls use a receiver and a function. *)
Definition invoke s (arity:nat) :=
  match arity,keyword s,stack s with
  | 0,false,Func Clock::NullSlot::xs => Some (after s (Stamp::xs) (history s))
  | 2,false,Input f::Count m::Checker::Func CheckMethod::xs =>
       Some (after s (PyNone::xs) (Decline m f::history s))
  | 3,false,Count limit::Input f::Count m::Func Verify::NullSlot::xs =>
       Some (after s (PyNone::xs) (Validate m f limit::history s))
  | 0,false,Func NewUnified::NullSlot::xs =>
       Some (after s (Instance false false::xs) (history s))
  | 1,false,Switch r::Func NewNative::NullSlot::xs =>
       Some (after s (Instance true r::xs) (history s))
  | 3,true,Switch t::Input f::Count m::Instance false r::Func Solve::xs =>
       finish s false r m f t xs
  | 2,false,Input f::Count m::Instance true r::Func Solve::xs =>
       finish s true r m f false xs
  | _,_,_ => None
  end.
Definition step s op :=
  match op with
  | Resume => Some s
  | Read i => Some (move s (local s i::stack s))
  | Constant limit => Some (move s (Count limit::stack s))
  | Global fn => Some (move s (Func fn::NullSlot::stack s))
  | TraceKeyword => Some (frame (stack s) (saved s) (timer s) (cached s) true (history s))
  | Call k => invoke s k
  | _ =>
      match op,stack s with
      | Field a,x::xs => read_attr s a x xs
      | Save AnswerVar,x::xs => Some (frame xs x (timer s) (cached s) (keyword s) (history s))
      | Save TimerVar,x::xs => Some (frame xs (saved s) x (cached s) (keyword s) (history s))
      | WriteOriginal,Self::x::xs => Some (frame xs (saved s) (timer s) x (keyword s) (history s))
      | Drop,_::xs => Some (move s xs)
      | _,_ => None
      end
  end.
Fixpoint execute (fuel:nat) (code:list Op) (s:Frame) : option (A.Reply*list Event) :=
  match fuel,code with
  | S _,Return::_ =>
      match stack s with
      | [Answer r] => Some (r,history s)
      | _ => None
      end
  | S k, IfPresent skip::rest =>
      match stack s with
      | [] => None
      | x::xs => execute k (match x with PyNone => rest | _ => skipn skip rest end) (move s xs)
      end
  | S k,op::rest =>
      match step s op with Some t => execute k rest t | None => None end
  | _,_ => None
  end.
Definition entry (warm:bool) :=
  frame [] EmptyLocal EmptyLocal
    (if warm then Instance na (if na then flag else false) else PyNone) false [].
Definition program := if na then nativeBytecode else unifiedBytecode.
Definition result warm := execute (length program) program (entry warm).
End Machine.
Lemma unifiedStep0 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (10 + z) unifiedBytecode (entry false flag warm) =
  execute n f flag response z (skipn 10 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma unifiedStep1 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (6 + z) (skipn 10 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Decline n f]) =
  execute n f flag response z (skipn 16 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Validate n f 128;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma unifiedStep2 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (7 + z) (skipn 16 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Validate n f 128;Decline n f]) =
  execute n f flag response (if warm then (4 + z) else z) (skipn 23 unifiedBytecode) (frame [] PyNone EmptyLocal (Instance false false) false [Validate n f 128;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep0 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (13 + z) nativeBytecode (entry true flag warm) =
  execute n f flag response z (skipn 13 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep1 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (6 + z) (skipn 13 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Decline n f]) =
  execute n f flag response z (skipn 19 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Validate n f 256;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep2 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (9 + z) (skipn 19 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Validate n f 256;Decline n f]) =
  execute n f flag response (if warm then (6 + z) else z) (skipn 28 nativeBytecode) (frame [] PyNone Stamp (Instance true flag) false [Validate n f 256;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Theorem compute_path : forall na n f flag response warm,
  result na n f flag response warm =
  Some (response,[Invoke (select na flag n) n f (if na then false else flag) response;
                  Validate n f (if na then 256 else 128);Decline n f]).
Proof.
  intros [] n f flag response warm.
  - refine (eq_trans (nativeStep0 n f flag response warm 22) _).
    refine (eq_trans (nativeStep1 n f flag response warm 16) _).
    refine (eq_trans (nativeStep2 n f flag response warm 7) _).
    destruct warm; reflexivity.
  - refine (eq_trans (unifiedStep0 n f flag response warm 22) _).
    refine (eq_trans (unifiedStep1 n f flag response warm 16) _).
    refine (eq_trans (unifiedStep2 n f flag response warm 9) _).
    destruct warm; reflexivity.
Qed.
Definition Engine := A.Build -> nat -> F.Formula -> bool -> A.Reply -> Prop.
Definition allowed (engine:Engine) (n:nat) (f:F.Formula) event :=
  match event with
  | Decline m g => m=n /\ g=f
  | Validate m g limit => 1<=m /\ m<=limit /\ length g<=cap
  | Invoke w m g trace r => engine w m g trace r
  end.
Definition Run (engine:Engine) w n f warm flag r :=
  select (P.native w) flag n = w /\
  exists response es,
    result (P.native w) n f flag response warm = Some (r,es) /\
    Forall (allowed engine n f) es.
Lemma route_limit : forall w, (if P.native w then 256 else 128) = D.limit_for (P.policy w).
Proof. intros []; reflexivity. Qed.
Theorem routing : forall engine w n f warm flag r, Run engine w n f warm flag r ->
  select (P.native w) flag n = w.
Proof. intros engine w n f warm flag r h. exact (proj1 h). Qed.
Theorem exact_run : forall engine w n f warm flag r, Run engine w n f warm flag r <->
  select (P.native w) flag n = w /\
  (1<=n /\ n<=D.limit_for (P.policy w) /\ length f<=cap) /\
  engine w n f (if P.native w then false else flag) r.
Proof.
  intros engine w n f warm flag r. split.
  - intros [eq [response [es [run checks]]]]. rewrite compute_path in run.
    injection run as reply trace. subst response. subst es.
    rewrite eq,route_limit in checks.
    inversion checks as [|e xs first rest]; subst.
    inversion rest as [|e xs second tail]; subst.
    exact (conj eq (conj second first)).
  - intros [eq [lim original]]. split. exact eq.
    exists r. eexists. split. apply compute_path.
    rewrite eq,route_limit. constructor. exact original. constructor. exact lim.
    constructor. split; reflexivity. constructor.
Qed.
Theorem bounds : forall engine w n f warm flag r, Run engine w n f warm flag r ->
  1<=n /\ n<=D.limit_for (P.policy w) /\ length f<=cap.
Proof. intros engine w n f warm flag r h. exact (proj1 (proj2 (proj1 (exact_run _ _ _ _ _ _ _) h))). Qed.
Theorem forwarded : forall engine w n f warm flag, Run engine w n f warm flag A.UNSAT ->
  engine w n f (if P.native w then false else flag) A.UNSAT.
Proof. intros engine w n f warm flag h. exact (proj2 (proj2 (proj1 (exact_run _ _ _ _ _ _ _) h))). Qed.
Print Assumptions compute_path.
Print Assumptions exact_run.
Print Assumptions bounds.
Print Assumptions forwarded.
End ByteBridge.

(* Loader, vector and callback on the same pre-optimization control flow.
   All other tests over data are free choices. The counter test is exact. *)
Require Import Coq.Arith.PeanoNat Coq.Lists.List Coq.Bool.Bool.
Import ListNotations.
Module LoaderBridge.
Module R := ReturnLink.
Module A := NegativeApi.
Module W := WitnessPath.
Module P := PackingLink.
Import R.
Inductive Event := Idle | Reset | Enter | Leave | Fetch | Append | Increment | Invoke.
Inductive Stage := Before | TestI | Body | Holding | Pushed | Full | After.
Definition instruction (w:A.Build) (s t:PC) := match w with
| A.Unified64 => match s,t with
  | L43,L44 => Reset
  | L59,L60 => Fetch
  | L85,L86 => Append
  | L87,L88 => Increment
  | L89,L45 => Enter
  | L89,L90 => Leave
  | L92,L93 => Invoke
  | _,_ => Idle end
| A.Unified128 => match s,t with
  | L43,L44 => Reset
  | L79,L80 => Fetch
  | L105,L106 => Append
  | L107,L108 => Increment
  | L109,L45 => Enter
  | L109,L110 => Leave
  | L112,L113 => Invoke
  | _,_ => Idle end
| A.NativeFast | A.NativeAdapter => match s,t with
  | L49,L50 => Reset
  | L67,L68 => Fetch
  | L109,L110 => Append
  | L117,L118 => Increment
  | L119,L51 => Enter
  | L119,L120 => Leave
  | L123,L124 => Invoke
  | _,_ => Idle end
end.
Definition stage (w:A.Build) (p:PC) := match w with
| A.Unified64 => match p with
  | L44 | L88 | L89 => TestI
  | L45 | L46 | L47 | L48 | L49 | L50 | L51 | L52 | L53 | L54 | L55 | L56 => Body
  | L57 | L58 | L59 => Body
  | L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 | L69 | L70 | L71 => Holding
  | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 | L80 | L81 | L82 | L83 => Holding
  | L84 | L85 => Holding
  | L86 | L87 => Pushed
  | L90 | L91 | L92 => Full
  | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 | L104 => After
  | L105 | L106 | L107 | L108 | L109 | L110 | L111 | L112 | L113 | L114 | L115 | L116 => After
  | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 => After
  | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 => After
  | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 => After
  | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 => After
  | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 => After
  | L177 | L178 | L179 | L180 | L181 => After
  | _ => Before end
| A.Unified128 => match p with
  | L44 | L108 | L109 => TestI
  | L45 | L46 | L47 | L48 | L49 | L50 | L51 | L52 | L53 | L54 | L55 | L56 => Body
  | L57 | L58 | L59 | L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 => Body
  | L69 | L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 => Body
  | L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 | L90 | L91 => Holding
  | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 => Holding
  | L104 | L105 => Holding
  | L106 | L107 => Pushed
  | L110 | L111 | L112 => Full
  | L113 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 => After
  | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 => After
  | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 => After
  | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 => After
  | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 => After
  | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 => After
  | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 => After
  | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 => After
  | _ => Before end
| A.NativeFast | A.NativeAdapter => match p with
  | L50 | L118 | L119 => TestI
  | L51 | L52 | L53 | L54 | L55 | L56 | L57 | L58 | L59 | L60 | L61 | L62 => Body
  | L63 | L64 | L65 | L66 | L67 => Body
  | L68 | L69 | L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 => Holding
  | L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 | L90 | L91 => Holding
  | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 => Holding
  | L104 | L105 | L106 | L107 | L108 | L109 => Holding
  | L110 | L111 | L112 | L113 | L114 | L115 | L116 | L117 => Pushed
  | L120 | L121 | L122 | L123 => Full
  | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 => After
  | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 => After
  | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 => After
  | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 => After
  | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 => After
  | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 => After
  | L196 | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 => After
  | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 => After
  | L220 | L221 | L222 | L223 | L224 | L225 | L226 | L227 | L228 => After
  | _ => Before end
end.
Definition guard_pc (w:A.Build) := match w with
| A.Unified64 => L89
| A.Unified128 => L109
| A.NativeFast | A.NativeAdapter => L119
end.
Definition pre_size (w:A.Build) := match w with
| A.Unified64 => 43
| A.Unified128 => 43
| A.NativeFast | A.NativeAdapter => 49
end.
Definition loop_size (w:A.Build) := match w with
| A.Unified64 => 31
| A.Unified128 => 51
| A.NativeFast | A.NativeAdapter => 53
end.

Definition transition p e :=
   match e with
   | Idle => Some p
   | Reset => match p with Before => Some TestI | _ => None end
   | Enter => match p with TestI => Some Body | _ => None end
   | Leave => match p with TestI => Some Full | _ => None end
   | Fetch => match p with Body => Some Holding | _ => None end
   | Append => match p with Holding => Some Pushed | _ => None end
   | Increment => match p with Pushed => Some TestI | _ => None end
   | Invoke => match p with Full => Some After | _ => None end
   end.
Definition action w e := instruction w (src e) (dst e).
Definition stage_dec : forall p q:Stage, {p=q}+{p<>q}.
Proof. decide equality. Defined.
Definition legal w e :=
  match transition (stage w (src e)) (action w e) with
  | Some p => if stage_dec p (stage w (dst e)) then
       match ins e,action w e with
       | Call,Invoke => true | Call,_ | _,Invoke => false | _,_ => true end
     else false
  | None => false
  end.
Theorem checked : forall w, forallb (legal w) (edges (code w)) = true.
Proof. intros []; reflexivity. Qed.
Lemma compatible : forall w e, In e (edges (code w)) ->
  transition (stage w (src e)) (action w e)=Some (stage w (dst e)) /\
  (ins e=Call -> action w e=Invoke).
Proof.
  intros w e mem. pose proof (proj1 (forallb_forall _ _) (checked w) _ mem) as ok.
  unfold legal in ok. destruct (transition _ _) as [p|]; [|discriminate].
  destruct (stage_dec _ _) as [eq|]; [|discriminate].
  split. rewrite eq. reflexivity.
  intro hit. rewrite hit in ok. destruct (action w e); try discriminate; reflexivity.
Qed.

Section Buffer.
Variable T:Type.
Variable w:A.Build.
Variable count:nat.
Variable read:nat -> T.
Variable engine:list T -> bool -> Prop.
Record State := Mem { i:nat; pending:option T; rows:list T }.
Definition blank := Mem 0 None [].
(* Calls pass exactly the current vector. Reading and appending are separate.
   No length invariant is imposed on the vector. *)
Inductive Move (b:bool) : Event -> State -> State -> Prop :=
| Still : forall s, Move b Idle s s
| Clear : forall j t xs, Move b Reset (Mem j t xs) (Mem 0 None xs)
| Yes : forall s, i s < count -> Move b Enter s s
| No : forall s, count<=i s -> Move b Leave s s
| Read : forall j t xs, Move b Fetch (Mem j t xs) (Mem j (Some (read j)) xs)
| Add : forall j t xs, Move b Append (Mem j (Some t) xs) (Mem j None (xs++[t]))
| Next : forall j t xs, Move b Increment (Mem j t xs) (Mem (S j) t xs)
| Use : forall s, engine (rows s) b -> Move b Invoke s s.
Inductive Path (b:bool) : PC -> Registers -> State -> Prop :=
| First : Path b (entry (code w)) empty blank
| Handler : Path b (handler (code w)) empty blank
| Go : forall e r s r' s', In e (edges (code w)) ->
    Path b (src e) r s -> Step b r (ins e) r' ->
    Move b (action w e) s s' -> Path b (dst e) r' s'.
Definition Run (answer:A.Reply) :=
  exists b pc r s z, Path b pc r s /\ In pc (returns (code w)) /\
    result r=Some z /\ python w z=answer.

Definition prefix j := map read (seq 0 j).
Definition inv b p s :=
  match p with
  | Before => rows s=[]
  | TestI => rows s=prefix (i s) /\ i s<=count
  | Body => rows s=prefix (i s) /\ i s<count
  | Holding => rows s=prefix (i s) /\ i s<count /\ pending s=Some (read (i s))
  | Pushed => rows s=prefix (S (i s)) /\ i s<count
  | Full => rows s=prefix count
  | After => rows s=prefix count /\ engine (prefix count) b
  end.
Lemma nextprefix : forall j, prefix (S j) = prefix j ++ [read j].
Proof.
  intro j. unfold prefix. replace (S j) with (j+1) by (rewrite Nat.add_1_r;reflexivity).
  rewrite seq_app,map_app. reflexivity.
Qed.
Lemma preserve : forall b p q ev s t, Move b ev s t ->
  transition p ev=Some q -> inv b p s -> inv b q t.
Proof.
  intros b p q ev s t step valid h.
  destruct step as [s|j t xs|s small|s done|j t xs|j t xs|j t xs|s use].
  1:{ inversion valid; subst. exact h. }
  all: destruct p; inversion valid; subst q; cbn [inv rows i pending] in *.
  - split. exact h. apply Nat.le_0_l.
  - exact (conj (proj1 h) small).
  - destruct h as [eq le]. rewrite (Nat.le_antisymm _ _ le done) in eq. exact eq.
  - exact (conj (proj1 h) (conj (proj2 h) eq_refl)).
  - destruct h as [eq [lt held]]. inversion held; subst.
    split. rewrite nextprefix. reflexivity. exact lt.
  - exact h.
  - rewrite h in use. exact (conj h use).
Qed.
Definition recorded (r:Registers) :=
  forall bit, status r=Some bit -> engine (prefix count) bit.
Lemma status_preserved : forall b e r r' s, In e (edges (code w)) ->
  recorded r -> inv b (stage w (dst e)) s -> Step b r (ins e) r' -> recorded r'.
Proof.
  intros b e r r' s mem old hold step.
  destruct (compatible _ _ mem) as [edge hit].
  remember (ins e) as op eqn:tag in step. destruct step; try exact old.
  rewrite (hit (eq_sym tag)) in edge.
  assert (post:stage w (dst e)=After).
  { destruct (stage w (src e)); simpl in edge; congruence. }
  rewrite post in hold. intros x eq. inversion eq; subst x. exact (proj2 hold).
Qed.
Theorem exact_path : forall b pc r s, Path b pc r s ->
  Reach w b pc r /\ inv b (stage w pc) s /\ recorded r.
Proof.
  intros b pc r s path. induction path as [| |e r s r' s' mem prior [reached [h seen]] step move].
  - split. constructor. split. destruct w; reflexivity. intros x no. discriminate.
  - split. apply Caught. split. destruct w; reflexivity. intros x no. discriminate.
  - pose proof (preserve _ _ _ _ _ _ move (proj1 (compatible w e mem)) h) as holds.
    split. exact (Take _ _ _ _ _ mem reached step). split. exact holds.
    exact (status_preserved _ _ _ _ _ mem seen holds step).
Qed.
Theorem every_unsat : Run A.UNSAT ->
  engine (map read (seq 0 count)) false /\ Public w (Some false) A.UNSAT.
Proof.
  intros [b [pc [r [s [z [path [terminal [eq reply]]]]]]]].
  destruct (exact_path _ _ _ _ path) as [reach [well seen]].
  pose proof (Returned _ _ _ _ _ reach terminal eq) as pub. rewrite reply in pub.
  pose proof (public_unsat _ _ pub) as bit. split.
  - exact (seen false bit).
  - rewrite bit in pub. exact pub.
Qed.
End Buffer.

Lemma readback_from : forall k m count j,
  map (P.load 64 k m) (seq j count) = P.readback 64 k m j count.
Proof.
  intros k m count. induction count as [|n ih]; intro j.
  - reflexivity.
  - simpl. rewrite ih. reflexivity.
Qed.
Theorem readback_exact : forall k m count,
  map (P.load 64 k m) (seq 0 count) = P.readback 64 k m 0 count.
Proof. intros. apply readback_from. Qed.
Print Assumptions checked.
Print Assumptions exact_path.
Print Assumptions every_unsat.
Print Assumptions readback_exact.

(* Reachability with an arbitrary count. Follow the pre-existing path
   by factoring it at the guard, and execute the loop body repeatedly. *)
Definition pre w := firstn (pre_size w) (W.route w).
Definition body w := firstn (loop_size w) (skipn (pre_size w) (W.route w)).
Definition post w := skipn (loop_size w) (skipn (pre_size w) (W.route w)).
Definition event_dec : forall p q:Event, {p=q}+{p<>q}.
Proof. decide equality. Defined.
Definition consume ev (acts:list Event) :=
  if event_dec ev Idle then Some acts else
  match acts with
  | [] => None
  | a::tail => if event_dec ev a then Some tail else None
  end.
Fixpoint walk w (route:list nat) acts pc r : option (PC * Registers) :=
  match route with
  | [] => match acts with [] => Some (pc,r) | _ => None end
  | k::ks =>
    match nth_error (edges (code w)) k with
    | None => None
    | Some e =>
      if Nat.eqb (W.number (src e)) (W.number pc) then
        match W.tick (ins e) r, consume (action w e) acts with
        | Some r',Some next => walk w ks next (dst e) r'
        | _,_ => None
        end
      else None
    end
  end.
Lemma blocks : forall w,
  walk w (pre w) [Reset] (entry (code w)) empty = Some (guard_pc w,empty) /\
  walk w (body w) [Enter;Fetch;Append;Increment] (guard_pc w) empty =
    Some (guard_pc w,empty) /\
  walk w (post w) [Leave;Invoke] (guard_pc w) empty = Some (W.exit_pc w,W.done).
Proof. intros []; repeat split; reflexivity. Qed.

Section Feasible.
Variable T:Type.
Variable w:A.Build.
Variable count:nat.
Variable read:nat -> T.
Variable engine:list T -> bool -> Prop.
Notation goes := (Move T count read engine false).
Notation reaches := (Path T w count read engine false).
Fixpoint drive (acts:list Event) (s t:State T) :=
  match acts with
  | [] => s=t
  | a::rest => exists mid, goes a s mid /\ drive rest mid t
  end.
Lemma consume_ok : forall ev acts next s t, consume ev acts=Some next ->
  drive acts s t -> exists mid, goes ev s mid /\ drive next mid t.
Proof.
  intros ev acts next s t. unfold consume. destruct (event_dec ev Idle) as [eq|diff].
  - intros hit run. inversion hit; subst. exists s. split. constructor. exact run.
  - destruct acts as [|a acts]; [discriminate|].
    destruct (event_dec ev a) as [same|miss]; [|discriminate].
    intros hit run. inversion hit; subst. exact run.
Qed.
Lemma execute_block : forall route acts pc r s t pc' r',
   walk w route acts pc r = Some (pc',r') ->
   reaches pc r s -> drive acts s t -> reaches pc' r' t.
Proof.
  intros route. induction route as [|k ks ih]; intros acts pc r s t pc' r' eq h d.
  - destruct acts; [|discriminate]. simpl in d. inversion eq; subst. exact h.
  - cbn [walk] in eq.
    destruct (nth_error (edges (code w)) k) as [e|] eqn:arc; [|discriminate].
    destruct (Nat.eqb _ _) eqn:test; [|discriminate]. apply W.same_pc in test. subst pc.
    destruct (W.tick (ins e) r) as [a|] eqn:tick; [|discriminate].
    destruct (consume (action w e) acts) as [next|] eqn:used; [|discriminate].
    destruct (consume_ok _ _ _ _ _ used d) as [u [move later]].
    refine (ih next _ _ u _ _ _ eq _ later).
    exact (Go T w count read engine false e r s a u (nth_error_In _ _ arc)
          h (W.tick_step _ _ _ tick) move).
Qed.
Definition at_test j := Mem T j None (prefix T read j).
Theorem test_reached : forall j, j<=count -> reaches (guard_pc w) empty (at_test j).
Proof.
  intros j. induction j as [|j ih]; intro le.
  - refine (execute_block _ _ _ _ (blank T) _ _ _ (proj1 (blocks w))
              (First T w count read engine false) _).
    exists (blank T). split. constructor. reflexivity.
  - pose proof (ih (Nat.le_trans _ _ _ (Nat.le_succ_diag_r j) le)) as prior.
    refine (execute_block _ _ _ _ _ _ _ _ (proj1 (proj2 (blocks w))) prior _).
    exists (at_test j). split. apply Yes. exact le.
    exists (Mem T j (Some (read j)) (prefix T read j)). split. constructor.
    exists (Mem T j None (prefix T read j++[read j])). split. constructor.
    exists (at_test (S j)). split.
    + unfold at_test. rewrite nextprefix. constructor.
    + reflexivity.
Qed.
Theorem false_reachable : engine (map read (seq 0 count)) false ->
    Run T w count read engine A.UNSAT.
Proof.
  intro call. assert (loaded : reaches (W.exit_pc w) W.done (at_test count)).
  { refine (execute_block _ _ _ _ _ _ _ _ (proj2 (proj2 (blocks w)))
             (test_reached count (Nat.le_refl _)) _).
    exists (at_test count). split. apply No. apply Nat.le_refl.
    exists (at_test count). split. apply Use. exact call. reflexivity. }
  exists false,(W.exit_pc w),W.done,(at_test count),(Nonnegative 0).
  split. exact loaded. split. destruct w; simpl; auto.
  split. reflexivity. destruct w; reflexivity.
Qed.
End Feasible.
Print Assumptions blocks.
Print Assumptions test_reached.
Print Assumptions false_reachable.


End LoaderBridge.

(* C++ extraction. Input to a group is a vector of indices, not a slot set.
   A write to bit p sets it permanently within that group's register. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module ExtractBridge.
Module I := NegativeInitial.
Module E := ExtendProof.
Module M := MemoryLink.
Module B := FallbackUnsat.
Module S := NegativeSearch.
Definition weight (b:bool) : nat := if b then 1 else 0.
(* BEGIN values *)
Definition index (p:I.Pattern) := let '(x,y,z):=p in
  weight x + 2 * weight y + 4 * weight z.
Definition constant (z:option nat) (rhs:bool) :=
  match z with
  | Some _ => if rhs then 105 else 150
  | None => if rhs then 9 else 6
  end.
Definition locations := [0;1;2;3;4;5;6;7].
Inductive Lane := First | Second | Third.
Definition shift (d:Lane) := match d with First=>1 | Second=>2 | Third=>4 end.
Definition expand (i j k w:nat) : E.Word :=
  fun t => (Nat.testbit w 0 && Nat.eqb t i) ||
           (Nat.testbit w 1 && Nat.eqb t j) ||
           (Nat.testbit w 2 && Nat.eqb t k).
(* END values *)
Definition zero : E.Word := fun _ => false.
Definition update (i j:nat) z (a w:E.Word) : E.Word :=
  fun t => orb (a t) (Nat.eqb t (index (I.coords i j z w))).
Definition pattern i j z ws := fold_left (update i j z) ws zero.
Definition tested (a:E.Word) (c:nat) :=
  forallb (fun t => negb (Nat.testbit c t) || a t) locations.
Lemma unique : forall p q, index p = index q -> p=q.
Proof.
  intros [[a b] c] [[x y] z].
  destruct a,b,c,x,y,z; intros h; try discriminate; reflexivity.
Qed.
Lemma updated : forall i j z ws a p,
  fold_left (update i j z) ws a (index p)=true ->
  a (index p)=true \/ M.slots i j z ws p.
Proof.
  intros i j z ws. induction ws as [|w ws go]; intros a p h.
  - left. exact h.
  - destruct (go _ _ h) as [one|rest].
    + unfold update in one. apply orb_true_iff in one. destruct one as [old|new].
      * left. exact old.
      * right. right. apply unique. symmetry. exact (proj1 (Nat.eqb_eq _ _) new).
    + right. left. exact rest.
Qed.
Lemma no_high_bits : forall i j z ws t, 8<=t -> pattern i j z ws t=false.
Proof.
  intros i j z ws t bound. unfold pattern.
  enough (stay:forall a:E.Word, a t=false -> fold_left (update i j z) ws a t=false).
  { apply stay. reflexivity. }
  induction ws as [|w ws ih]; intros a old. exact old.
  apply ih. unfold update. rewrite old. apply Nat.eqb_neq. intro h.
  assert (index (I.coords i j z w)<8).
  { destruct (I.coords i j z w) as [[x y] b]. apply Nat.ltb_lt. destruct x,y,b; reflexivity. }
  rewrite <-h in H. exact (Nat.lt_irrefl t (Nat.lt_le_trans _ _ _ H bound)).
Qed.
Print Assumptions no_high_bits.
Lemma hit : forall i j z ws p, pattern i j z ws (index p)=true -> M.slots i j z ws p.
Proof.
  intros i j z ws p h. destruct (updated i j z ws zero p h) as [init|seen].
  discriminate. exact seen.
Qed.
Lemma covering : forall i j z ws b, tested (pattern i j z ws) (constant z b)=true ->
   I.required z b (M.slots i j z ws).
Proof.
  intros i j z ws b ok. unfold tested in ok. rewrite forallb_forall in ok.
  destruct z as [k|], b; cbn [I.required]; repeat split;
    apply hit; match goal with
    | |- ?a (index ?p)=true =>
      exact (ok (index p) (ltac:(cbv; auto 10)))
    end.
Qed.
Definition pos (i j k:nat) (d:Lane) :=
  match d with First => i | Second => j | Third => k end.
Definition distinct (i j k:nat) := i<>j /\ i<>k /\ j<>k.
Lemma active : forall i j k d, distinct i j k ->
   I.mask i j (Some k) (pos i j k d)=true.
Proof.
  intros i j k d [a [b c]]. unfold I.mask,I.tail,I.pin,E.Sum.
  destruct d; cbn [pos]; rewrite Nat.eqb_refl;
    repeat rewrite (proj2 (Nat.eqb_neq _ _) a);
    repeat rewrite (proj2 (Nat.eqb_neq _ _) b);
    repeat rewrite (proj2 (Nat.eqb_neq _ _) c);
    repeat rewrite (proj2 (Nat.eqb_neq _ _) (not_eq_sym a));
    repeat rewrite (proj2 (Nat.eqb_neq _ _) (not_eq_sym b));
    repeat rewrite (proj2 (Nat.eqb_neq _ _) (not_eq_sym c)); reflexivity.
Qed.
Lemma support_xor : forall i j k d, distinct i j k -> forall t,
  E.Sum (I.mask i j (Some k)) (I.pin (pos i j k d)) t =
  M.Clear (I.mask i j (Some k)) (pos i j k d) t.
Proof.
  intros i j k d dis t. unfold E.Sum,I.pin,M.Clear.
  destruct (Nat.eqb t (pos i j k d)) eqn:h.
  - apply Nat.eqb_eq in h. subst t. rewrite (active _ _ _ _ dis). reflexivity.
  - destruct (I.mask i j (Some k) t); reflexivity.
Qed.
Definition local_bits w d (b:bool) :=
  let a:=Nat.testbit w 0 in let u:=Nat.testbit w 1 in let v:=Nat.testbit w 2 in
    match d with First => (b,u,v) | Second => (a,b,v) | Third => (a,u,b) end.
Lemma unpack : forall i j k d w b, distinct i j k ->
  I.coords i j (Some k) (M.At (pos i j k d) b (expand i j k w)) = local_bits w d b.
Proof.
  intros i j k d w b [ij [ik jk]]. unfold I.coords,I.third,M.At,expand.
  rewrite !Nat.eqb_refl, (proj2 (Nat.eqb_neq _ _) ij), (proj2 (Nat.eqb_neq _ _) ik),
    (proj2 (Nat.eqb_neq _ _) jk), (proj2 (Nat.eqb_neq _ _) (not_eq_sym ij)),
    (proj2 (Nat.eqb_neq _ _) (not_eq_sym ik)), (proj2 (Nat.eqb_neq _ _) (not_eq_sym jk)).
  rewrite !andb_false_r, !andb_true_r. repeat rewrite orb_false_r. repeat rewrite orb_false_l.
  destruct d; cbn [pos local_bits];
    repeat match goal with
      | |- context [Nat.eq_dec ?x ?y] => destruct (Nat.eq_dec x y); try congruence
    end; reflexivity.
Qed.
Lemma adjacent : forall w d b, w<8 -> Nat.land w (shift d)=0 ->
  index (local_bits w d b)=if b then Nat.lor w (shift d) else w.
Proof.
  intros w d b small. apply Nat.ltb_lt in small.
  destruct w as [|[|[|[|[|[|[|[|w]]]]]]]]; try discriminate;
    destruct d,b; intro h; try discriminate; reflexivity.
Qed.
Lemma pair_hits : forall i j k ws d w, distinct i j k -> w<8 ->
  Nat.land w (shift d)=0 -> pattern i j (Some k) ws w=true ->
  pattern i j (Some k) ws (Nat.lor w (shift d))=true ->
  forall b, M.slots i j (Some k) ws
    (I.coords i j (Some k) (M.At (pos i j k d) b (expand i j k w))).
Proof.
  intros i j k ws d w dt bound missing low high b.
  apply hit. rewrite (unpack i j k d w b dt), (adjacent w d b bound missing).
  destruct b; assumption.
Qed.
Print Assumptions support_xor.
Print Assumptions covering.
Print Assumptions pair_hits.
(* The two sorted copies are observed through source row indices. A valid
   read states which row was copied and identifies its whole support. *)
Definition observe (cs:B.Rows) r :=
  snd (nth r cs (zero,zero)).
Definition selected (cs:B.Rows) i j z (rs:list nat) :=
  Forall (fun r => nth_error cs r = Some (I.mask i j z,observe cs r)) rs.
Lemma reads : forall cs i j z rs, selected cs i j z rs ->
  M.Reads cs i j z (map (observe cs) rs).
Proof.
  intros cs i j z rs h. induction h as [|r rs h tail ih].
  - constructor.
  - constructor. eapply nth_error_In. exact h. exact ih.
Qed.
Definition push i j z ws (q:S.DB) (rhs:bool) :=
  if tested (pattern i j z ws) (constant z rhs)
  then q++[(I.mask i j z,rhs)] else q.
Lemma push_ok : forall n raw cs i j z ws q rhs, M.Log n raw cs q ->
  I.inside n i j z -> M.Reads cs i j z ws ->
  M.Log n raw cs (push i j z ws q rhs).
Proof.
  intros n raw cs i j z ws q rhs prev bounds load. unfold push.
  destruct (tested _ _) eqn:h.
  - exact (M.EmitEquation n raw cs q i j z ws rhs prev bounds load (covering _ _ _ _ _ h)).
  - exact prev.
Qed.
Definition choices := flat_map (fun w => [(w,First);(w,Second);(w,Third)]) locations.
Definition enabled (a:E.Word) w d :=
  ((w <? 8) && a w) && ((Nat.land w (shift d) =? 0) && a (Nat.lor w (shift d))).
Definition child i j k d w :=
  (M.Clear (I.mask i j (Some k)) (pos i j k d),expand i j k w).
Fixpoint emit i j k ws (xs:list (nat*Lane)) (cs:B.Rows) :=
  match xs with
  | [] => cs
  | (w,d)::tail =>
      let next := if enabled (pattern i j (Some k) ws) w d
                  then cs++[child i j k d w] else cs in
      emit i j k ws tail next
  end.
Lemma older : forall cs i j z ws more,
  M.Reads cs i j z ws -> M.Reads (cs++more) i j z ws.
Proof.
  intros cs i j z ws more h. induction h as [|w ws old rest ih].
  - constructor.
  - constructor. apply in_or_app. left. assumption. exact ih.
Qed.
Lemma emit_ok : forall n raw i j k ws q xs cs, M.Log n raw cs q ->
  I.inside n i j (Some k) -> distinct i j k -> M.Reads cs i j (Some k) ws ->
  M.Log n raw (emit i j k ws xs cs) q.
Proof.
  intros n raw i j k ws q xs. induction xs as [|[w d] xs ih]; intros cs prev range dt read.
  - exact prev.
  - cbn [emit]. destruct (enabled _ _ _) eqn:h.
    + unfold enabled in h. rewrite !andb_true_iff in h.
      destruct h as [[small lo] [unset hi]].
      apply ih.
      * exact (M.EmitPair n raw cs q i j k ws (pos i j k d) (expand i j k w)
          prev range read (active i j k d dt) (pair_hits i j k ws d w dt
           (proj1 (Nat.ltb_lt w 8) small) (proj1 (Nat.eqb_eq _ _) unset) lo hi)).
      * exact range.
      * exact dt.
      * apply older. exact read.
    + apply ih; assumption.
Qed.
(* The popcount guard is evaluated on the eight relevant positions. *)
Definition enabled_pairs (a:E.Word) := 2 <=? length (filter a locations).
Definition pass3 i j k ws cs :=
  if enabled_pairs (pattern i j (Some k) ws) then emit i j k ws choices cs else cs.
Definition triple i j k ws q :=
  push i j (Some k) ws (push i j (Some k) ws q true) false.
Definition binary i j ws q :=
  push i j None ws (push i j None ws q false) true.
(* The first phase appends pair rows. The second phase can see these
   through the enlarged vector, while the first reads its fixed snapshot. *)
Inductive Triples (n:nat) (raw:B.Rows) : B.Rows -> S.DB -> Prop :=
| Start : Triples n raw raw []
| Group3 : forall cs q i j k rs,
  Triples n raw cs q ->
  i<n -> j<n -> k<n -> distinct i j k -> selected raw i j (Some k) rs ->
  Triples n raw (pass3 i j k (map (observe raw) rs) cs)
       (triple i j k (map (observe raw) rs) q).
Inductive Scan (n:nat) (raw:B.Rows) : B.Rows -> S.DB -> Prop :=
| ChangePass : forall cs q, Triples n raw cs q -> Scan n raw cs q
| Group2 : forall cs q i j rs,
  Scan n raw cs q -> i<n -> j<n -> i<>j -> selected cs i j None rs ->
  Scan n raw cs (binary i j (map (observe cs) rs) q).
Lemma prefix_emit : forall i j k ws xs cs, exists tail, emit i j k ws xs cs = cs++tail.
Proof.
  intros i j k ws xs. induction xs as [|[w d] xs ih]; intro cs.
  - exists []. symmetry. apply app_nil_r.
  - cbn [emit]. destruct (enabled _ _ _).
    + destruct (ih (cs++[child i j k d w])) as [extra eq].
      exists (child i j k d w::extra). rewrite eq,<-app_assoc. reflexivity.
    + apply ih.
Qed.
Lemma triples_ok : forall n raw cs q, Triples n raw cs q ->
  M.Log n raw cs q /\ exists tail, cs=raw++tail.
Proof.
  intros n raw cs q tr. induction tr as [|cs q i j k rs prev [ok [tail eq]] ri rj rk dt sel].
  - split. apply M.Begin. exists []. symmetry. apply app_nil_r.
  - assert (range:I.inside n i j (Some k)) by (exact (conj ri (conj rj rk))).
    assert (read: M.Reads cs i j (Some k) (map (observe raw) rs)).
    { rewrite eq. apply older. apply reads. exact sel. }
    assert (post:M.Log n raw cs (triple i j k (map (observe raw) rs) q)).
    { unfold triple. apply push_ok; try assumption. apply push_ok; assumption. }
    unfold pass3. destruct (enabled_pairs _).
    + split. apply emit_ok; assumption.
      destruct (prefix_emit i j k (map (observe raw) rs) choices cs) as [extra h].
      exists (tail++extra). rewrite h,eq,app_assoc. reflexivity.
    + split. exact post. exists tail. exact eq.
Qed.
Theorem extraction : forall n raw cs q, Scan n raw cs q -> M.Log n raw cs q.
Proof.
  intros n raw cs q run. induction run as [cs q tr|cs q i j rs tr ih ri rj dt sel].
  - exact (proj1 (triples_ok _ _ _ _ tr)).
  - assert (range:I.inside n i j None) by (exact (conj ri (conj rj Logic.I))).
    pose proof (reads _ _ _ _ _ sel) as read. unfold binary.
    apply push_ok; try assumption. apply push_ok; assumption.
Qed.
Print Assumptions reads.
Print Assumptions emit_ok.
Print Assumptions triples_ok.
Print Assumptions extraction.
End ExtractBridge.

(* Boolean row loops, both terminal rank cases and the candidate indices. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat Coq.Sorting.Permutation.
Import ListNotations.
Module RankBridge.
Module E := ExtendProof.
Module X := NegativeExtend.
Module B := FallbackUnsat.
Module R := NegativeRank.
Definition mask := E.Word.
Definition bounded (n:nat) (u:mask) := forall i, u i=true -> i<n.
Definition zero : mask := fun _ => false.
Definition nonzero n (u:mask) := existsb u (seq 0 n).
Definition equal n (a b:mask) := forallb (fun i => Bool.eqb (a i) (b i)) (seq 0 n).
Definition decode (s:E.State) (k v:mask) :=
  forall i, k i=X.K s i /\ v i=E.Stored s i.
(* BEGIN projected mask expressions *)
Definition pass (x:mask) (c:R.Clause) : mask :=
  fun i => andb (xorb (x i) (snd c i)) (fst c i).
Definition hit (k v:mask) (c:R.Clause) : mask :=
  fun i => andb (andb (xorb (v i) (snd c i)) (fst c i)) (k i).
Definition remain (k:mask) (c:R.Clause) : mask :=
  fun i => andb (fst c i) (negb (k i)).
Definition mark (old:mask) (c:R.Clause) : mask :=
  fun i => orb (old i) (fst c i).
Definition add_bits (old u:mask) : mask :=
  fun i => orb (old i) (u i).
(* END projected mask expressions *)
Definition used (cs:B.Rows) := fold_left mark cs zero.
Definition valid n (cs:B.Rows) x := forallb (fun c => nonzero n (pass x c)) cs.
Definition step n k v a c :=
  if nonzero n (hit k v c) then a else
    let u := remain k c in if nonzero n u then add_bits a u else a.
Definition active n cs k v := fold_left (step n k v) cs zero.
Definition entries n (a:mask) := filter a (seq 0 n).
Definition count n cs k v := length (entries n (active n cs k v)).
Definition gate n cs k v :=
  if valid n cs v then false else
  if equal n k (used cs) then true else Nat.eqb (count n cs k v) 0.
Definition Stop cs s := exists n k v, B.Within n cs /\ decode s k v /\ gate n cs k v=true.

Lemma nz : forall n a, nonzero n a=true <-> exists i, i<n /\ a i=true.
Proof.
  intros n a. unfold nonzero. rewrite existsb_exists. split.
  - intros [i [mem val]]. exists i. apply in_seq in mem. exact (conj (proj2 mem) val).
  - intros [i [lt val]]. exists i. split. apply in_seq. exact (conj (Nat.le_0_l i) lt). exact val.
Qed.
Lemma off : forall n a, nonzero n a=false -> forall i, i<n -> a i<>true.
Proof.
  intros n a h i lt hi. assert (nonzero n a=true) by (apply nz; exists i; auto). congruence.
Qed.
Lemma rejected : forall n cs s k v, B.Within n cs -> decode s k v -> valid n cs v=false ->
  exists c, In c cs /\ forall i, fst c i=true -> E.Stored s i=snd c i.
Proof.
  intros n cs s k v bound dec bad. unfold valid in bad.
  induction cs as [|c tail ih]. discriminate.
  simpl in bad. destruct (nonzero n (pass v c)) eqn:h.
  - destruct ih as [d [mem fail]].
    + intros d hd. apply bound. right. exact hd.
    + exact bad.
    + exists d. split. right. exact mem. exact fail.
  - exists c. split. left. reflexivity. intros i use.
    pose proof (off n _ h i (bound c (or_introl eq_refl) i use)) as nope.
    change (andb (xorb (v i) (snd c i)) (fst c i) <> true) in nope. rewrite use,(proj2 (dec i)) in nope.
    destruct (E.Stored s i),(snd c i); try reflexivity; contradiction.
Qed.
Lemma register : forall cs, exists bits, R.Registered cs bits /\
    forall i, bits i <-> used cs i=true.
Proof.
  intro cs. induction cs using rev_ind.
  - exists R.blank. split. constructor. intros i. split. contradiction. discriminate.
  - destruct IHcs as [bits [reg eq]]. exists (fun i=>bits i \/ fst x i=true).
    split. exact (R.Append cs bits x reg).
    intro i. unfold used. rewrite fold_left_app. cbn [fold_left]. unfold mark.
    rewrite orb_true_iff,eq. reflexivity.
Qed.
Lemma used_range : forall n cs, B.Within n cs -> bounded n (used cs).
Proof.
  intros n cs. induction cs using rev_ind.
  - intros _ i bit. discriminate.
  - intros h i bit. unfold used in bit. rewrite fold_left_app in bit.
    cbn [fold_left] in bit. unfold mark in bit. apply orb_true_iff in bit.
    destruct bit as [old|last].
    + apply IHcs. intros c hc. apply h. apply in_or_app. left. exact hc. exact old.
    + apply (h x). apply in_or_app. right. left. reflexivity. exact last.
Qed.
Theorem closed_case : forall n cs s k v, B.Within n cs -> decode s k v ->
  equal n k (used cs)=true ->
  exists bits, R.Registered cs bits /\ forall i, bits i -> exists b, s i=Some b.
Proof.
  intros n cs s k v bound dec same. destruct (register cs) as [bits [reg eq]].
  exists bits. split. exact reg. intros i h. apply (proj1 (eq i)) in h.
  assert (mem:In i (seq 0 n)).
  { apply in_seq. split. apply Nat.le_0_l. exact (used_range n cs bound i h). }
  unfold equal in same.
  pose proof (proj1 (forallb_forall _ _) same i mem) as seen.
  change (Bool.eqb (k i) (used cs i)=true) in seen. rewrite h,(proj1 (dec i)) in seen. unfold X.K in seen.
  destruct (s i) as [b|]. exists b. reflexivity. discriminate.
Qed.
Lemma xor_on : forall a b:bool, a<>b -> xorb a b=true.
Proof.
  intros [] [] h; try reflexivity; exfalso; apply h; reflexivity.
Qed.
Lemma hit_ok : forall n s k v c, decode s k v -> bounded n (fst c) ->
   nonzero n (hit k v c)=true <-> R.Hit s c.
Proof.
  intros n s k v c d bound. rewrite nz. split.
  - intros [i [lt found]]. unfold hit in found.
    rewrite (proj1 (d i)),(proj2 (d i)) in found.
    unfold X.K,E.Stored in found. apply andb_true_iff in found.
    destruct found as [bits yes]. apply andb_true_iff in bits. destruct bits as [xor use].
    destruct (s i) as [b|] eqn:pos. 2:{ discriminate yes. }
    exists i,b. split. exact use. split. exact pos.
    intro eq. rewrite eq in xor. rewrite Bool.xorb_nilpotent in xor. discriminate xor.
  - intros [i [b [use [fixed neq]]]]. exists i. split. exact (bound i use).
    unfold hit. rewrite use,(proj1 (d i)),(proj2 (d i)). unfold X.K,E.Stored.
    rewrite fixed. assert (xb:xorb b (snd c i)=true).
    { apply xor_on. exact neq. }
    change (andb (andb (xorb b (snd c i)) true) true=true). rewrite xb. reflexivity.
Qed.
Lemma rest_ok : forall s k v c, decode s k v ->
   forall i, remain k c i=true <-> R.Unknown s c i.
Proof.
  intros s k v c d i. unfold remain,R.Unknown. rewrite andb_true_iff,(proj1 (d i)).
  unfold X.K. destruct (s i); simpl; split; intros [h r]; split; try assumption;
    try reflexivity; discriminate.
Qed.
Definition tracks n (a:mask) (bits:R.Bits) :=
  bounded n a /\ forall i, a i=true <-> bits i.
Lemma scan : forall n cs s k v, B.Within n cs -> decode s k v ->
  forall a bits, tracks n a bits ->
  exists last, R.Scan s cs bits last /\ tracks n (fold_left (step n k v) cs a) last.
Proof.
  intros n cs s k v bound dec. induction cs as [|c cs ih]; intros a bits hist.
  - exists bits. split. constructor. exact hist.
  - assert (rest:B.Within n cs).
    { intros e h. apply bound. right. exact h. }
    assert (bc:bounded n (fst c)). { exact (bound c (or_introl eq_refl)). }
    specialize (ih rest). cbn [fold_left]. unfold step at 2. cbn zeta.
    destruct (nonzero n (hit k v c)) eqn:flag.
    + destruct (ih a bits hist) as [last [tr ok]]. exists last. split.
      apply R.Satisfied. exact (proj1 (hit_ok _ _ _ _ _ dec bc) flag). exact tr. exact ok.
    + destruct (nonzero n (remain k c)) eqn:keep.
      * assert (bump:tracks n (add_bits a (remain k c)) (fun i=>bits i \/ R.Unknown s c i)).
        { destruct hist as [range eq]. unfold add_bits. split.
          - intros i h. apply orb_true_iff in h. destruct h as [h|h]. exact (range i h).
            exact (bc i (proj1 (proj1 (rest_ok _ _ _ _ dec i) h))).
          - intro i. rewrite orb_true_iff,eq,(rest_ok _ _ _ _ dec i). reflexivity. }
        destruct (ih _ _ bump) as [last [tr ok]]. exists last. split.
        apply R.Accumulate. intro yes. apply (proj2 (hit_ok _ _ _ _ _ dec bc)) in yes.
        rewrite yes in flag. discriminate. exact tr. exact ok.
      * destruct (ih _ _ hist) as [last [tr ok]]. exists last. split.
        apply R.NoRemainder. intros i unknown.
        apply (off n _ keep i (bc i (proj1 unknown))).
        exact (proj2 (rest_ok _ _ _ _ dec i) unknown). exact tr. exact ok.
Qed.
Lemma active_ok : forall n cs s k v, B.Within n cs -> decode s k v ->
  exists bits, R.Scan s cs R.blank bits /\ tracks n (active n cs k v) bits.
Proof.
  intros n cs s k v bound dec. apply (scan n cs s k v bound dec zero R.blank).
  split. intros i h. discriminate. intros i. split. discriminate. contradiction.
Qed.

(* Subtract one in a little-endian bit vector. There is an incoming
   borrow at j exactly when all less significant positions were zero. *)
Definition borrow a j := negb (nonzero j a).
Definition cut (a:mask) : mask := fun j => andb (a j) (xorb (a j) (borrow a j)).
Definition first (a:mask) i := a i=true /\ nonzero i a=false.
Lemma drops_one : forall a i, first a i ->
  forall j, cut a j=true <-> a j=true /\ i<>j.
Proof.
  intros a i [set clear] j. unfold cut,borrow.
  destruct (Nat.lt_trichotomy j i) as [le|[e|gt]].
  - destruct (a j) eqn:t. exfalso. exact (off _ _ clear j le t).
    split. discriminate. intros [bad _]. discriminate.
  - subst j. rewrite set,clear. simpl. split. discriminate.
    intros [_ neq]. contradiction.
  - assert (nzj:nonzero j a=true). { apply nz. exists i. auto. }
    rewrite nzj. destruct (a j).
    + split. intros _. split. reflexivity. exact (Nat.lt_neq _ _ gt).
      intros _. reflexivity.
    + split. discriminate. intros [bad _]. discriminate.
Qed.
Inductive Pop (n:nat) : mask -> list nat -> Prop :=
| Empty : forall a, nonzero n a=false -> Pop n a []
| RecordBit : forall a i rows, first a i -> Pop n (cut a) rows -> Pop n a (i::rows).
Theorem writes : forall n a rows, Pop n a rows -> forall bits, tracks n a bits ->
  R.Enumerate bits rows.
Proof.
  intros n a rows seq0. induction seq0 as [a none|a i rows lo tr ih]; intros bits [lt eq].
  - apply R.Stop. intros i mem. apply (proj2 (eq i)) in mem.
    exact (off n _ none i (lt i mem) mem).
  - apply R.Write. exact (proj1 (eq i) (proj1 lo)). apply ih. split.
    + intros j mem. exact (lt j (proj1 (proj1 (drops_one _ _ lo j) mem))).
    + intro j. rewrite (drops_one _ _ lo j),eq. reflexivity.
Qed.
Definition Order n cs s order := exists k v rows,
  B.Within n cs /\ decode s k v /\ Pop n (active n cs k v) rows /\ Permutation rows order.
Theorem ranked : forall n cs s order, Order n cs s order -> R.Rank cs s order.
Proof.
  intros n cs s order [k [v [rows [bound [dec [run perm]]]]]].
  destruct (active_ok _ _ _ _ _ bound dec) as [bits [tr same]].
  exists bits,rows. split. exact tr. split. exact (writes _ _ _ run _ same). exact perm.
Qed.
Theorem in_bounds : forall n cs s order, Order n cs s order -> Forall (fun i=>i<n) order.
Proof.
  intros n cs s order h. pose proof (ranked _ _ _ _ h) as tr.
  destruct h as [k [v [rows [bound _]]]].
  apply Forall_forall. intros i mem.
  destruct (R.fresh _ _ _ tr i mem) as [_ [c [hc yes]]]. exact (bound c hc i yes).
Qed.
Theorem length_bound : forall n cs s order, Order n cs s order -> length order<=n.
Proof.
  intros n cs s order h. apply (R.count_bound cs s order n (ranked _ _ _ _ h)).
  destruct h as [k [v [rows [bound _]]]]. exact bound.
Qed.
Lemma positions : forall n a bits, tracks n a bits ->
   forall i, In i (entries n a) <-> bits i.
Proof.
  intros n a bits [lt eq] i. unfold entries. rewrite filter_In, in_seq.
  split. intros [_ hit]. exact (proj1 (eq i) hit).
  intro b. apply (proj2 (eq i)) in b. split.
  split. apply Nat.le_0_l. exact (lt i b). exact b.
Qed.
Theorem pop_count : forall n a rows, Pop n a rows -> bounded n a ->
  length rows=length (entries n a).
Proof.
  intros n a rows run bound. assert (same:tracks n a (fun i=>a i=true)).
  { split. exact bound. intros i. reflexivity. }
  destruct (R.order_exact _ _ (writes _ _ _ run _ same)) as [members nd].
  apply Permutation_length. apply NoDup_Permutation. exact nd.
  unfold entries. apply NoDup_filter. apply seq_NoDup.
  intro i. rewrite (positions _ _ _ same). apply members.
Qed.
Lemma rank_zero : forall n cs s k v, B.Within n cs -> decode s k v ->
  count n cs k v=0 -> R.Rank cs s [].
Proof.
  intros n cs s k v bound dec none.
  destruct (active_ok _ _ _ _ _ bound dec) as [bits [tr same]].
  exists bits,[]. split. exact tr. split.
  - apply R.Stop. intros i bit. apply (proj2 (positions _ _ _ same i)) in bit.
    unfold count in none. destruct (entries n (active n cs k v)).
    inversion bit. discriminate.
  - constructor.
Qed.
Theorem stops : forall cs s, Stop cs s -> ProductionLink.exit cs s.
Proof.
  intros cs s [n [k [v [bound [dec run]]]]].
  unfold gate in run. destruct (valid n cs v) eqn:root. discriminate.
  split. exact (rejected _ _ _ _ _ bound dec root).
  destruct (equal n k (used cs)) eqn:h.
  - left. exact (closed_case _ _ _ _ _ bound dec h).
  - right. apply Nat.eqb_eq in run. exact (rank_zero _ _ _ _ _ bound dec run).
Qed.
Print Assumptions rejected.
Print Assumptions closed_case.
Print Assumptions active_ok.
Print Assumptions drops_one.
Print Assumptions writes.
Print Assumptions ranked.
Print Assumptions in_bounds.
Print Assumptions length_bound.
Print Assumptions pop_count.
Theorem stop_after_loop : forall n cs s k v rows order,
  B.Within n cs -> decode s k v -> valid n cs v=false ->
  Pop n (active n cs k v) rows -> Permutation rows order -> length order=0 ->
  Stop cs s.
Proof.
  intros n cs s k v rows order bound dec invalid run perm none.
  exists n,k,v. split. exact bound. split. exact dec. unfold gate. rewrite invalid.
  destruct (equal n k (used cs)). reflexivity.
  destruct (active_ok _ _ _ _ _ bound dec) as [bits [_ [lt _]]].
  apply Nat.eqb_eq. unfold count. rewrite <- (pop_count _ _ _ run lt).
  rewrite (Permutation_length perm). exact none.
Qed.
Print Assumptions stop_after_loop.
Print Assumptions stops.
End RankBridge.

(* The four C++ repair methods, retaining only control paths leading to a
   successful commitment. An extension records its raw mask and value.
   Each logical request is justified by the instruction operands below. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module RepairBridge.
Module L := ExtendLink.
Module E := ExtendProof.
Module X := NegativeExtend.
Module N := NegativeRepair.
Module W := WitnessRef.
Module B := FallbackUnsat.
Module S := NegativeSearch.
Module P := ProductionLink.
Definition bit (t:nat) : E.Word := fun i => Nat.eqb i t.
Definition zero : E.Word := fun _ => false.
Definition any (n:nat) (m:E.Word) := existsb m (seq 0 n).
Lemma detected : forall n m, any n m=true ->
  exists i, m i=true.
Proof.
  intros n m h. apply existsb_exists in h. destruct h as [i [_ b]]. now exists i.
Qed.
Lemma absent : forall n m, any n m=false -> forall i, i<n -> m i=false.
Proof.
  intros n m h i small. destruct (m i) eqn:on; [|reflexivity].
  assert (t:any n m=true).
  { apply existsb_exists. exists i. split.
    - apply in_seq. split. apply Nat.le_0_l. exact small.
    - exact on. }
  congruence.
Qed.
(* BEGIN repair expressions *)
Definition overlap (c:W.Packed) (m:E.Word) : E.Word :=
  fun i => andb (fst c i) (m i).
Definition overwrite (v:E.Word) (c:W.Packed) (m:E.Word) : E.Word :=
  fun i => andb (andb (xorb (v i) (snd c i)) (m i)) (fst c i).
Definition test (c:W.Packed) (m:E.Word) (flip:bool) : E.Word :=
  fun i => if flip then fst c i else andb (fst c i) (negb (m i)).
Definition bad (c:W.Packed) (m:E.Word) (flip:bool) : E.Word :=
  fun i => if flip then xorb (snd c i) (m i) else snd c i.
Definition clash (s:E.State) (b k:E.Word) : E.Word :=
  fun i => andb (andb (xorb (E.Stored s i) (b i)) (X.K s i)) (k i).
Definition block (d:E.State) (k:E.Word) : E.Word :=
  fun i => andb (X.K d i) (negb (k i)).
Definition toggle (s d:E.State) (k:E.Word) : E.Word :=
  fun i => andb (xorb (E.Stored s i) (E.Stored d i)) (negb (k i)).
Definition occupied (s d:E.State) (k:E.Word) (g:nat) : E.Word :=
  fun i => andb (bit g i) (orb (orb (X.K d i) (X.K s i)) (k i)).
Definition protect (k:E.Word) (g:nat) : E.Word :=
  fun i => orb (k i) (bit g i).
Definition preferred (up down t:nat) : E.Word :=
  if Nat.leb down up then bit t else zero.
Definition other (t:nat) (v:E.Word) : E.Word :=
  fun i => xorb (bit t i) (v i).
(* END repair expressions *)
Definition literal t (v:bool) := if v then bit t else zero.
Lemma requested : forall t v,
  L.request (L.mk (bit t) (literal t v) (N.pick t v)).
Proof.
  intros t v i. simpl. unfold N.pick,X.K,E.Stored,literal,bit,zero.
  destruct v, (Nat.eqb i t); split; intros; try reflexivity; discriminate.
Qed.
Lemma opposite : forall t v,
  L.request (L.mk (bit t) (other t (literal t v)) (N.pick t (negb v))).
Proof.
  intros t v i. simpl. unfold N.pick,X.K,E.Stored,other,literal,bit,zero.
  destruct v, (Nat.eqb i t); split; intros; try reflexivity; discriminate.
Qed.
Lemma preimage : forall c m f,
  L.request (L.mk (test c m f) (bad c m f) (N.check c m f)).
Proof.
  intros c m f i. simpl. unfold N.check,X.K,E.Stored,test,bad.
  destruct f, (fst c i), (m i); split; intros; try reflexivity; discriminate.
Qed.
Lemma free : forall n s d k g, g<n -> any n (occupied s d k g)=false ->
  s g=None /\ d g=None /\ k g=false.
Proof.
  intros n s d k g small h. pose proof (absent _ _ h g small) as e.
  unfold occupied,bit,X.K in e. rewrite Nat.eqb_refl in e.
  destruct (s g),(d g),(k g); try discriminate. repeat split.
Qed.
Section Helpers.
Variable rr:L.Reducer.
Variable n:nat.
Variable cs:B.Rows.
Variable q:S.DB.
(* Ghost arguments annotate physical calls. They never decide a mask test. *)
Definition invoke (s:E.State) (k v:E.Word) (req:E.State) (o:option E.State) :=
  exists u z, L.Load cs u /\
    L.Execute rr n q u (L.canonical s) (L.mk k v req) z /\ o=L.project z.
Definition ext := L.Call rr n cs q.
Lemma callback : forall s k v req o, invoke s k v req o ->
  L.request (L.mk k v req) -> ext s req o.
Proof.
  intros s k v req o [u [z [load [run output]]]] match0.
  exists u,(L.canonical s),(L.mk k v req),z. split. exact load.
  split. apply L.represented. split. exact match0.
  split. exact run. split. reflexivity. split. reflexivity. exact output.
Qed.
(* A true result from refute either stopped at the extension or passed both
   short-circuit tests on copies of its post-extension state. *)
Fixpoint positive (depth:nat) (s:E.State) (k v:E.Word) (req:E.State) : Prop :=
  exists out, invoke s k v req out /\
    match out with
    | None => True
    | Some a =>
      match depth with
      | 0 => False
      | S j => exists t, t<n /\
        positive j a (bit t) zero (N.pick t false) /\
        positive j a (bit t) (bit t) (N.pick t true)
      end
    end.
Lemma both_sides : forall depth s k v req, positive depth s k v req ->
  L.request (L.mk k v req) -> N.Refute ext s req.
Proof.
  induction depth as [|j ih]; intros s k v req run match0; simpl in run;
    destruct run as [out [op next]]; pose proof (callback _ _ _ _ _ op match0) as h;
    destruct out as [a|]; try (apply N.Miss; exact h).
  - contradiction.
  - destruct next as [t [_ [l r]]].
    exact (N.Both _ _ _ _ t h (ih _ _ _ _ l (requested t false))
                                (ih _ _ _ _ r (requested t true))).
Qed.
Definition line (s:E.State) (m v:E.Word) (flip:bool) (depth:nat) (c:W.Packed) :=
  if negb (any n (overlap c m)) then True
  else if andb (negb flip) (any n (overwrite v c m)) then True
  else if any n (clash s (bad c m flip) (test c m flip)) then True
  else positive depth s (test c m flip) (bad c m flip) (N.check c m flip).
Lemma xor_neq : forall a b, xorb a b=true -> a<>b.
Proof. intros [] [] h; simpl in h; congruence. Qed.
Lemma checked : forall s m v flip depth (c:W.Packed), (forall i, fst c i=true -> i<n) ->
  line s m v flip depth c -> N.Passed ext s m v flip c.
Proof.
  intros s m v f dep c inside run. unfold line in run.
  destruct (any n (overlap c m)) eqn:touch.
  - cbn [negb] in run.
    destruct (negb f && any n (overwrite v c m)) eqn:good.
    + apply andb_true_iff in good. destruct good as [no hit].
      apply negb_true_iff in no. apply N.SetTrue. exact no.
      destruct (detected _ _ hit) as [i word]. exists i.
      unfold overwrite in word. apply andb_true_iff in word. destruct word as [a b].
      apply andb_true_iff in a. destruct a as [diff active].
      split. exact b. split. exact active.
      exact (xor_neq _ _ diff).
    + destruct (any n (clash s (bad c m f) (test c m f))) eqn:cl.
      * apply N.Clashes. destruct (detected _ _ cl) as [i h].
        exists i,(E.Stored s i),(bad c m f i).
        unfold clash in h. apply andb_true_iff in h. destruct h as [t mask].
        apply andb_true_iff in t. destruct t as [diff have].
        split.
        -- unfold X.K in have. unfold E.Stored. destruct (s i); [reflexivity|discriminate].
        -- split.
           ++ destruct (preimage c m f i) as [known data].
              specialize (data mask). cbn [L.k L.v L.ghost] in known,data.
              unfold X.K in known. unfold E.Stored in data.
              destruct (N.check c m f i). rewrite data. reflexivity. congruence.
           ++ exact (xor_neq _ _ diff).
      * apply N.Proved. exact (both_sides _ _ _ _ _ run (preimage c m f)).
  - apply N.Untouched. intros i h. pose proof (absent _ _ touch i (inside i h)) as off.
    unfold overlap in off. rewrite h in off. exact off.
Qed.
Fixpoint scan (s:E.State) m v flip depth (xs:B.Rows) : Prop :=
  match xs with
  | [] => True
  | c::rest => line s m v flip depth c /\ scan s m v flip depth rest
  end.
Lemma all_rows : forall s m v flip depth, B.Within n cs ->
  scan s m v flip depth cs -> N.Safe cs ext s m v flip.
Proof.
  intros s m v f d ok h. unfold N.Safe. remember cs as xs.
  clear Heqxs. induction xs as [|c xs ih]. constructor.
  destruct h as [one rest]. constructor.
  - exact (checked _ _ _ _ _ _ (ok c (or_introl eq_refl)) one).
  - apply ih. intros b mem. exact (ok b (or_intror mem)). exact rest.
Qed.

(* All successful direct return codes and both checked guard values. *)
Definition direct (s d:E.State) (k:E.Word) (t code:nat) :=
  (code=1 /\ scan s (bit t) (E.Stored d) false 0 cs) \/
  (code=2 /\ scan s (block d k) (E.Stored d) false 0 cs) \/
  (code=3 /\ scan s (toggle s d k) zero true 0 cs) \/
  (code=1 /\ scan s (bit t) (E.Stored d) false 1 cs).
Lemma direct_ok : forall s d k t code, B.Within n cs ->
   direct s d k t code -> N.Repair cs ext s d k t.
Proof.
  intros s d k t code width [[_ h]|[[_ h]|[[_ h]|[_ h]]]].
  - apply (N.Leaf _ _ _ _ _ _ N.Single). exact (all_rows _ _ _ _ _ width h).
  - apply (N.Leaf _ _ _ _ _ _ N.Block). exact (all_rows _ _ _ _ _ width h).
  - apply (N.Leaf _ _ _ _ _ _ N.Toggle). exact (all_rows _ _ _ _ _ width h).
  - apply (N.Leaf _ _ _ _ _ _ N.Single). exact (all_rows _ _ _ _ _ width h).
Qed.
Definition continuation := E.State -> E.State -> E.Word -> nat -> nat -> Prop.
Definition side (recur:continuation) s d k t g (value:bool) :=
  exists a, invoke s (bit g) (literal g value) (N.pick g value) a /\
  match a with
  | None => True
  | Some u => exists b code,
      invoke d (bit g) (literal g value) (N.pick g value) (Some b) /\
      code<>0 /\ recur u b (protect k g) t code
  end.
Definition guarded (recur:continuation) s d k t :=
  exists g, g<n /\ any n (occupied s d k g)=false /\
    side recur s d k t g false /\ side recur s d k t g true.
Definition post (recur:continuation) := forall s d k t code,
  recur s d k t code -> N.Repair cs ext s d k t.
Lemma half : forall recur, post recur -> forall s d k t g j,
  side recur s d k t g j ->
  exists a b, ext s (N.pick g j) a /\
    forall u, a=Some u ->
      ext d (N.pick g j) (Some b) /\ N.Repair cs ext u b (N.plus k g) t.
Proof.
  intros recur ih s d k t g j [a [run next]].
  pose proof (callback _ _ _ _ _ run (requested g j)) as checked0.
  destruct a as [u|].
  - destruct next as [b [code [call0 [_ child]]]].
    exists (Some u),b. split. exact checked0. intros w eq. injection eq. intro e. subst w.
    split. exact (callback _ _ _ _ _ call0 (requested g j)).
    exact (ih _ _ _ _ _ child).
  - exists None,d. split. exact checked0. intros u eq. discriminate.
Qed.
Lemma guard_ok : forall recur, post recur -> forall s d k t,
   guarded recur s d k t -> N.Repair cs ext s d k t.
Proof.
  intros recur ih s d k t [g [small [zero0 [low high]]]].
  destruct (free _ _ _ _ _ small zero0) as [hs [hd hk]].
  destruct (half _ ih _ _ _ _ _ _ low) as [a [b [sa da]]].
  destruct (half _ ih _ _ _ _ _ _ high) as [x [y [sx dy]]].
  apply (N.Guard cs ext s d k t g (fun j:bool=>if j then x else a)
                                    (fun j:bool=>if j then y else b) hs hd hk).
  - intros []; [exact sx|exact sa].
  - intros [] u eq. exact (proj1 (dy _ eq)). exact (proj1 (da _ eq)).
  - intros [] u eq. exact (proj2 (dy _ eq)). exact (proj2 (da _ eq)).
Qed.
Fixpoint program (readings:nat) : continuation :=
  match readings with
  | 0 => direct
  | S j => fun s d k t code =>
       direct s d k t code \/ (code=4 /\ guarded (program j) s d k t)
  end.
Lemma trees : forall readings, B.Within n cs -> post (program readings).
Proof.
  induction readings as [|j ih]; intros width s d k t code h.
  - exact (direct_ok _ _ _ _ _ width h).
  - destruct h as [leaf|[_ both]].
    + exact (direct_ok _ _ _ _ _ width leaf).
    + exact (guard_ok _ (ih width) _ _ _ _ both).
Qed.
Definition writes (s u:E.State) :=
  exists t up down src code, t<n /\
    invoke s (bit t) (other t (preferred up down t))
       (N.pick t (negb (down <=? up))) (Some src) /\
    invoke s (bit t) (preferred up down t)
       (N.pick t (down <=? up)) (Some u) /\
    code<>0 /\ program 2 src u (X.K s) t code.
Theorem write_refines : forall s u, B.Within n cs ->
  writes s u -> N.Attempt cs ext s true u.
Proof.
  intros s u width [t [up [down [src [code [_ [l [r [_ go]]]]]]]]].
  apply (N.Commit cs ext s t (down <=? up) src u).
  - exact (callback _ _ _ _ _ l (opposite t (down <=? up))).
  - exact (callback _ _ _ _ _ r (requested t (down <=? up))).
  - exact (trees 2 width _ _ _ _ _ go).
Qed.
End Helpers.
Definition Commit n cs q s u :=
  B.Within n cs /\ writes ReduceLink.Exec n cs q s u.
Theorem commits : forall n cs q s u,
  Commit n cs q s u -> P.commit n cs q s u.
Proof.
  intros n cs q s u [width h].
  exact (write_refines ReduceLink.Exec n cs q s u width h).
Qed.
Print Assumptions preimage.
Print Assumptions both_sides.
Print Assumptions checked.
Print Assumptions all_rows.
Print Assumptions guard_ok.
Print Assumptions trees.
Print Assumptions commits.
End RepairBridge.

(* Small steps with explicitly suspended OR operands. Nothing in Step or
   Exec refers to the previous recursive evaluation relation. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module StackBridge.
Module E := ExtendProof.
Module N := NegativeSearch.
Module L := SearchLink.
Definition Frames := list (nat * E.State).
Inductive PC :=
| Start (depth:nat) (s:E.State)
| Probe (depth:nat) (s:E.State) (j:nat) (ix:list nat) (p:L.Cache)
| LeftDone (depth:nat) (s:E.State) (j t:nat) (ts:list nat) (p:L.Cache) (l:option E.State)
| RightDone (depth:nat) (s:E.State) (j t:nat) (ts:list nat) (p:L.Cache) (l r:option E.State)
| Dispatch (depth:nat) (s:E.State) (p:L.Cache)
| Ret (b:bool).
Record Machine := M { point:PC; db:N.DB; pending:Frames }.
(* BEGIN lowered controls *)
Definition cap (native:bool) (d:nat) := if Nat.eqb d 0 then 10 else if native then 1 else 4.
Definition left (i:nat) := N.ask i false.
Definition right (i:nat) := N.ask i true.
Definition update (j:nat) (p:L.Cache) (a b:E.State) :=
  if Nat.eqb j 0 then (a,b) else p.
Definition first (yes:bool) (p:L.Cache) := if yes then snd p else fst p.
Definition second (yes:bool) (p:L.Cache) := if yes then fst p else snd p.
Definition push d yes p q k :=
  M (Start (S d) (first yes p)) q ((S d,second yes p)::k).
Definition resume (b:bool) d v q k :=
  if b then M (Ret true) q k else M (Start d v) q k.
Definition restart d (o:option E.State) :=
  match o with Some u => Start d u | None => Ret false end.
(* END lowered controls *)
(* Iterating over the supplied set-bit order and duplicate tests. *)
Fixpoint put (a:E.State) t (todo:list (nat*bool)) (q:N.DB) : N.DB * bool :=
  match todo with
  | [] => (q,false)
  | (i,true)::xs => (fst (put a t xs (q++[L.link t i a])),true)
  | (_,false)::xs => put a t xs q
  end.
Lemma put_trace : forall n t s a b todo q,
  L.Adds n t s a b q (map (@fst nat bool) todo)
    (fst (put a t todo q)) (snd (put a t todo q)).
Proof.
  intros n t s a b todo. induction todo as [|[i use] xs ih]; intro q.
  - constructor.
  - destruct use; simpl.
    + eapply L.Append. exact (ih (q++[L.link t i a])).
    + apply L.Skip. exact (ih q).
Qed.
Definition emit n d s t a b q q' (changed:bool) :=
  ~L.active (L.same s a b t) /\
  ((q'=q /\ changed=false) \/
   (L.eligible d q (L.both s a b t) /\
    exists todo, Forall (fun i => i<n /\ L.both s a b t i=true) (map (@fst nat bool) todo)
               /\ put a t todo q=(q',changed))).
Lemma observed : forall n d s t a b q q' change, emit n d s t a b q q' change ->
  L.observe n d q s a b t q' change.
Proof.
  intros n d s t a b q q' ch witness. destruct witness as [none cases]. destruct cases as [quiet|[gate [todo [bits code]]]].
  - split. exact none. left. exact quiet.
  - split. exact none. right. split.
    + exact gate.
    + exists (map (@fst nat bool) todo). split. exact bits.
      pose proof (put_trace n t s a b todo q) as r. rewrite code in r. exact r.
Qed.
Section CPU.
Variable n:nat.
Variable ext:L.Callback.
Variable stop:L.Halt.
Variable commit:L.Repair.
Variable native:bool.
Inductive Step : Machine -> Machine -> Prop :=
| Hit : forall d s q k, Step (M (Start d s) q k) (M (Ret true) q k)
| Dead : forall d s q k, stop s -> Step (M (Start d s) q k) (M (Ret false) q k)
| Rank : forall d s q k order, order<>[] -> Forall (fun i=>i<n) order ->
  Step (M (Start d s) q k)
       (M (Probe d s 0 (firstn (cap native d) order) (N.Blank,N.Blank)) q k)
| EndFor : forall d s j p q k,
  Step (M (Probe d s j [] p) q k) (M (Dispatch d s p) q k)
| TryLeft : forall d s j t ts p q k l, ext q s (left t) l ->
  Step (M (Probe d s j (t::ts) p) q k) (M (LeftDone d s j t ts p l) q k)
| AcceptLeft : forall d s j t ts p q k l,
  Step (M (LeftDone d s j t ts p l) q k) (M (Ret true) q k)
| TryRight : forall d s j t ts p q k l r, ext q s (right t) r ->
  Step (M (LeftDone d s j t ts p l) q k) (M (RightDone d s j t ts p l r) q k)
| AcceptRight : forall d s j t ts p q k l r,
  Step (M (RightDone d s j t ts p l r) q k) (M (Ret true) q k)
| NoSide : forall d s j t ts p q k,
  Step (M (RightDone d s j t ts p None None) q k) (M (Ret false) q k)
| KeepA : forall d s j t ts p q k a,
  Step (M (RightDone d s j t ts p (Some a) None) q k) (M (Start d a) q k)
| KeepB : forall d s j t ts p q k b,
  Step (M (RightDone d s j t ts p None (Some b)) q k) (M (Start d b) q k)
| Equal : forall d s j t ts p q k a b o, L.active (L.same s a b t) ->
  ext q s (L.request s a b t) o ->
  Step (M (RightDone d s j t ts p (Some a) (Some b)) q k) (M (restart d o) q k)
| Insert : forall d s j t ts p q k a b q' o, emit n d s t a b q q' true ->
  ext q' s N.Blank o ->
  Step (M (RightDone d s j t ts p (Some a) (Some b)) q k) (M (restart d o) q' k)
| Advance : forall d s j t ts p q k a b q', emit n d s t a b q q' false ->
  Step (M (RightDone d s j t ts p (Some a) (Some b)) q k)
       (M (Probe d s (S j) ts (update j p a b)) q' k)
| Repaired : forall s p q k u, commit q s u ->
  Step (M (Dispatch 0 s p) q k) (M (Start 0 u) q k)
| Won : forall d s p q k,
  Step (M (Dispatch d s p) q k) (M (Ret true) q k)
| Call : forall d s p q k yes,
  Step (M (Dispatch d s p) q k) (push d yes p q k)
| Return : forall b d v q k,
  Step (M (Ret b) q ((d,v)::k)) (resume b d v q k).
Inductive Steps : Machine -> Machine -> Prop :=
| Here : forall m, Steps m m
| Next : forall m m' z, Step m m' -> Steps m' z -> Steps m z.
Definition Exec d q s b z := Steps (M (Start d s) q []) (M (Ret b) z []).

Variable ext':L.Callback.
Variable stop':L.Halt.
Variable commit':L.Repair.
Hypothesis ex : forall q s d o, ext q s d o -> ext' q s d o.
Hypothesis st : forall s, stop s -> stop' s.
Hypothesis co : forall q s u, commit q s u -> commit' q s u.
Variable final:bool.
Variable last:N.DB.
Definition run := L.Run n ext' stop' commit' native.
Fixpoint close (k:Frames) (b:bool) (q:N.DB) : Prop :=
  match k with
  | [] => b=final /\ q=last
  | (d,v)::rest =>
      if b then close rest true q else
      exists r z, run d q v r z /\ close rest r z
  end.
Definition done d s q k := exists r z, run d q s r z /\ close k r z.
Definition tail d s p q k :=
  close k true q \/
  (d=0 /\ exists u, commit' q s u /\ done d u q k) \/
  (exists yes, done (S d) (first yes p) q ((S d,second yes p)::k)).
Definition after d s k q signal :=
  match signal with
  | L.Capture => close k true q
  | L.Jump None => close k false q
  | L.Jump (Some u) => done d u q k
  | L.Exhausted p => tail d s p q k
  end.
Definition loop d s j ix p q k :=
  exists q' event, L.Walk n ext' d q s j ix p q' event /\ after d s k q' event.
Definition means (m:Machine) :=
  let q:=db m in let k:=pending m in
  match point m with
  | Start d s => done d s q k
  | Probe d s j ix p => loop d s j ix p q k
  | LeftDone d s j t ts p l => ext' q s (left t) l -> loop d s j (t::ts) p q k
  | RightDone d s j t ts p l r =>
      ext' q s (left t) l -> ext' q s (right t) r -> loop d s j (t::ts) p q k
  | Dispatch d s p => tail d s p q k
  | Ret b => close k b q
  end.
Lemma win : forall d s q k q', close k true q' -> done d s q k.
Proof.
  intros d s q k q' w. exists true,q'. split. apply L.ReturnTrue. apply L.Found. exact w.
Qed.
Lemma compose : forall d s q k q' event,
  L.Probes n ext' native d q s q' event -> after d s k q' event -> done d s q k.
Proof.
  intros d s q k q' event prob aft.
  destruct event as [|[u|]|p].
  - exact (win d s q k q' aft).
  - destruct aft as [r [z [body endp]]]. exists r,z. split.
    eapply L.Continue. apply L.Take. exact prob. exact body. exact endp.
  - exists false,q'. split. apply L.ReturnFalse. apply L.Take. exact prob. exact aft.
  - destruct aft as [ok|[[zero [u [act [r [z [body endp]]]]]]|[yes [res [db1 [firstcall endp]]]]]].
    + exact (win d s q k q' ok).
    + exists r,z. split.
      eapply L.Continue. eapply L.Recommit. exact prob. subst d. reflexivity. exact act.
      exact body. exact endp.
    + assert (fork:L.Round n ext' stop' commit' native d q s q'
                (L.Fork (first yes p,second yes p))).
      { exact (L.Branch n ext' stop' commit' native d q s q' p yes prob). }
      destruct res.
      * exists true,db1. split.
        eapply L.ShortCircuit. exact fork. exact firstcall. exact endp.
      * destruct endp as [r [z [child finish]]]. exists r,z. split.
        eapply L.OtherChild. exact fork. exact firstcall. exact child. exact finish.
Qed.
Lemma step_back : forall m m', Step m m' -> means m' -> means m.
Proof.
  intros m m' h. destruct h; cbn [means point pending db]; intro next.
  - exact (win d s q k q next).
  - exists false,q. split. apply L.ReturnFalse. apply L.Halted. exact (st s H). exact next.
  - destruct next as [q' [ev [walk aft]]].
    eapply compose. exists order. split. exact H. split. exact H0. exact walk. exact aft.
  - exists q,(L.Exhausted p). split. constructor. exact next.
  - exact (next (ex _ _ _ _ H)).
  - intro x. exists q,L.Capture. split. apply L.Seen. exact next.
  - intro x. exact (next x (ex _ _ _ _ H)).
  - intros x y. exists q,L.Capture. split. apply L.Seen. exact next.
  - intros x y. exists q,(L.Jump None). split.
    eapply L.Miss. exact x. exact y. reflexivity. exact next.
  - intros x y. exists q,(L.Jump (Some a)). split.
    eapply L.Miss. exact x. exact y. reflexivity. exact next.
  - intros x y. exists q,(L.Jump (Some b)). split.
    eapply L.Miss. exact x. exact y. reflexivity. exact next.
  - intros x y. exists q,(L.Jump o). split.
    eapply L.Common. exact x. exact y. reflexivity. exact H. exact (ex _ _ _ _ H0).
    destruct o; exact next.
  - intros x y. exists q',(L.Jump o). split.
    eapply L.NewRows. exact x. exact y. reflexivity. exact (observed _ _ _ _ _ _ _ _ _ H).
    exact (ex _ _ _ _ H0). destruct o; exact next.
  - intros x y. destruct next as [z [ev [walk aft]]]. exists z,ev. split.
    eapply L.More. exact x. exact y. reflexivity. exact (observed _ _ _ _ _ _ _ _ _ H).
    exact walk. exact aft.
  - right. left. split. reflexivity. exists u. split. exact (co _ _ _ H). exact next.
  - left. exact next.
  - right. right. exists yes. exact next.
  - destruct b; exact next.
Qed.
Theorem backwards : forall a b, Steps a b -> means b -> means a.
Proof.
  intros a b t. induction t as [m|m m' z one more ih]; intro v.
  exact v. exact (step_back m m' one (ih v)).
Qed.
End CPU.
Theorem refines_with : forall n (ext:L.Callback) (stop:L.Halt) (commit:L.Repair) (ext':L.Callback) (stop':L.Halt) (commit':L.Repair),
    (forall q s d o, ext q s d o -> ext' q s d o) ->
    (forall s, stop s -> stop' s) ->
    (forall q s u, commit q s u -> commit' q s u) ->
    forall native depth q s result last,
    Exec n ext stop commit native depth q s result last ->
    L.Run n ext' stop' commit' native depth q s result last.
Proof.
  intros n ext stop commit ext' stop' commit' ex st co native d q s r z tr.
  pose proof (backwards n ext stop commit native ext' stop' commit' ex st co r z
     _ _ tr (conj eq_refl eq_refl)) as ok.
  change (done n native ext' stop' commit' r z d s q []) in ok.
  destruct ok as [b [q' [proof [rb eq]]]]. subst b q'. exact proof.
Qed.
Theorem refines : forall n ext stop commit native d q s r z,
    Exec n ext stop commit native d q s r z ->
    L.Run n ext stop commit native d q s r z.
Proof.
  intros n ext stop commit.
  exact (refines_with n ext stop commit ext stop commit
    (fun _ _ _ _ h=>h) (fun _ h=>h) (fun _ _ _ h=>h)).
Qed.
Print Assumptions put_trace.
Print Assumptions observed.
Print Assumptions compose.
Print Assumptions step_back.
Print Assumptions backwards.
Print Assumptions refines_with.
Print Assumptions refines.
End StackBridge.


(* Adapter-to-loader compatibility for both the ordinary output and conflict. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module AdapterBridge.
Module A := AdapterLink.
Module P := PackingLink.
Module N := NativeRewrite.
Module H := RewriteRef.

Definition Roots (n:nat) (r:H.Table) :=
  forall i v, r i = Some v -> fst v < n.
Lemma written : forall n r i v, Roots n r -> fst v<n ->
  Roots n (H.record r i v).
Proof.
  intros n r i v ok small j u atj. unfold H.record in atj.
  destruct (Nat.eq_dec j i).
  - inversion atj. subst. exact small.
  - exact (ok _ _ atj).
Qed.
Theorem range : forall g n xs stack pc r, A.Reach g n xs stack pc r ->
  (forall x, In x xs -> x<n) /\ Roots n r.
Proof.
  intros g n xs stack pc r h.
  induction h as [|xs x r v tr [choices good] hx|xs x r tr [choices good] empty|
    xs s y r tr ih|xs s y r tr ih|xs s y z d tail r v tr ih hy hz|
    xs s y z d tail r v tr [choices good] hy hz].
  - split.
    + intros x mem. apply in_seq in mem. exact (proj2 mem).
    + intros i v read. discriminate.
  - split. intros u mem. apply choices. right. exact mem. exact good.
  - split.
    + intros u mem. apply choices. right. exact mem.
    + apply written. exact good. apply choices. left. reflexivity.
  - exact ih.
  - exact ih.
  - exact ih.
  - split. exact choices. apply written. exact good.
    unfold A.want. destruct d; exact (good _ _ hy).
Qed.
Lemma unambiguous : forall row, N.keep row=true ->
  forall x y, In x row -> In y row -> fst x=fst y -> x=y.
Proof.
  intros row keep [i a] [j b] hx hy same. cbn in same. subst j.
  unfold N.keep in keep. apply negb_true_iff in keep.
  assert (absent: ~In (N.opp (i,a)) row).
  { intro found. assert (conflict:existsb (N.opposite_present row) row=true).
    { rewrite existsb_exists. exists (i,a). split. exact hx.
      unfold N.opposite_present. destruct (in_dec _ _ _); [reflexivity|contradiction]. }
    congruence. }
  destruct a,b; try reflexivity; exfalso; apply absent; exact hy.
Qed.
Lemma projected : forall row:N.Row, NoDup row ->
  (forall x y, In x row -> In y row -> fst x=fst y -> x=y) ->
  NoDup (map (@fst nat bool) row).
Proof.
  intros row nd. induction nd as [|x xs absent nd ih]; intro injective.
  - constructor.
  - cbn. constructor.
    + intro found. apply in_map_iff in found. destruct found as [y [eq mem]].
      assert (e:y=x).
      { apply injective. right. exact mem. left. reflexivity. exact eq. }
      subst y. contradiction.
    + apply ih. intros a b ha hb. apply injective; right; assumption.
Qed.
Lemma valid_row : forall n r c, Roots n r -> P.Bound n c ->
  N.keep (N.unique (map (N.replace (H.total r)) c))=true ->
  P.Normal n (N.unique (map (N.replace (H.total r)) c)).
Proof.
  intros n r c roots bounded keep. split.
  - unfold P.Bound in *. rewrite Forall_forall in bounded. rewrite Forall_forall.
    intros y mem. apply (proj1 (N.unique_in _ _)) in mem. apply in_map_iff in mem.
    destruct mem as [x [eq source]]. subst y. unfold N.replace. cbn [fst].
    unfold H.total. destruct (r (fst x)) as [v|] eqn:read.
    + exact (roots _ _ read).
    + exact (bounded _ source).
  - apply projected. unfold N.unique. apply NoDup_rev. apply NoDup_nodup.
    apply unambiguous. exact keep.
Qed.
Theorem normal : forall n f g, A.Run n f g -> Forall (P.Normal n) g.
Proof.
  intros n f g h. destruct h as [bs ps edges r domain collect built tr|
    bs ps edges xs s i j d rem r v w domain collect built tr hi hj mismatch].
  - rewrite A.emitted. unfold N.rewrite. rewrite Forall_forall.
    intros row mem. apply filter_In in mem. destruct mem as [mem keep].
    apply in_map_iff in mem. destruct mem as [c [eq source]]. subst row.
    apply valid_row.
    + exact (proj2 (range _ _ _ _ _ _ tr)).
    + unfold P.Bound. rewrite Forall_forall. intros x hx. exact (domain c x source hx).
    + exact keep.
  - constructor. split; constructor. constructor.
Qed.
Print Assumptions range.
Print Assumptions unambiguous.
Print Assumptions normal.
End AdapterBridge.

(* The graph is generated from the three pinned pre-optimization dumps.
   Tags annotate the source and destination of each individual action.
   Execution does not consult the tags. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module SolveBridge.
Module B := FallbackUnsat.
Module J := EngineLink.
Module E := ExtendProof.
Module P := PairLink.
Module X := NegativeExtend.
Module S := NegativeSearch.
Module L := ExtendLink.
Module A := NegativeApi.
Inductive Tag := Inlet | Units | Algebra | Prepare | Gate | Pairs | Tail | Fail | Success | Done.
Inductive Op := Silent | Collect | UnitZero | Multi | Hit | Taken | Assign | ScanDone
  | NoEq | FailEq | LiveEq | Win | FailInit | LiveInit | NativeInit | Enter | Skip
  | FirstLost | FirstOK | DoublyLost | Learn | Drop | ForceLost | Forced | Leave
  | Search | Zero | One.
Record Edge := Arc { src:nat; action:Op; dst:nat }.
Record Graph := CFG { marks:list Tag; arcs:list Edge; finals:list nat }.
Definition graph64 := CFG
  [Inlet; Inlet; Units; Units; Units; Units; Fail; Done; Units; Units; Units; Units; Fail; Done; Units; Units; Algebra; Algebra; Fail; Fail; Fail; Done; Prepare; Success; Success; Success; Done; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Fail; Done; Tail; Done]
  [Arc 0 Silent 1;
   Arc 1 Collect 2;
   Arc 2 Silent 3;
   Arc 2 Silent 4;
   Arc 3 Silent 4;
   Arc 4 Silent 15;
   Arc 5 UnitZero 6;
   Arc 5 Silent 8;
   Arc 6 Zero 7;
   Arc 8 Silent 9;
   Arc 8 Multi 15;
   Arc 9 Hit 10;
   Arc 9 Silent 11;
   Arc 10 Silent 15;
   Arc 11 Taken 12;
   Arc 11 Assign 14;
   Arc 12 Zero 13;
   Arc 14 Silent 15;
   Arc 15 Silent 5;
   Arc 15 ScanDone 16;
   Arc 16 Silent 17;
   Arc 16 NoEq 34;
   Arc 17 FailEq 18;
   Arc 17 LiveEq 22;
   Arc 18 Silent 19;
   Arc 18 Silent 20;
   Arc 19 Silent 20;
   Arc 20 Zero 21;
   Arc 22 Win 23;
   Arc 22 Silent 27;
   Arc 23 Silent 24;
   Arc 23 Silent 25;
   Arc 24 Silent 25;
   Arc 25 One 26;
   Arc 27 Silent 28;
   Arc 27 Silent 29;
   Arc 28 Silent 29;
   Arc 29 Silent 30;
   Arc 29 Silent 33;
   Arc 30 Silent 31;
   Arc 30 Silent 32;
   Arc 31 Silent 32;
   Arc 32 Silent 33;
   Arc 33 Silent 34;
   Arc 34 FailInit 35;
   Arc 34 LiveInit 37;
   Arc 35 Zero 36;
   Arc 37 Search 38]
  [7; 13; 21; 26; 36; 38].
Definition graph128 := CFG
  [Inlet; Inlet; Units; Units; Units; Units; Fail; Done; Units; Units; Units; Units; Fail; Done; Units; Units; Algebra; Algebra; Fail; Fail; Fail; Done; Prepare; Success; Success; Success; Done; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Fail; Done; Tail; Done]
  [Arc 0 Silent 1;
   Arc 1 Collect 2;
   Arc 2 Silent 3;
   Arc 2 Silent 4;
   Arc 3 Silent 4;
   Arc 4 Silent 15;
   Arc 5 UnitZero 6;
   Arc 5 Silent 8;
   Arc 6 Zero 7;
   Arc 8 Silent 9;
   Arc 8 Multi 15;
   Arc 9 Hit 10;
   Arc 9 Silent 11;
   Arc 10 Silent 15;
   Arc 11 Taken 12;
   Arc 11 Assign 14;
   Arc 12 Zero 13;
   Arc 14 Silent 15;
   Arc 15 Silent 5;
   Arc 15 ScanDone 16;
   Arc 16 Silent 17;
   Arc 16 NoEq 34;
   Arc 17 FailEq 18;
   Arc 17 LiveEq 22;
   Arc 18 Silent 19;
   Arc 18 Silent 20;
   Arc 19 Silent 20;
   Arc 20 Zero 21;
   Arc 22 Win 23;
   Arc 22 Silent 27;
   Arc 23 Silent 24;
   Arc 23 Silent 25;
   Arc 24 Silent 25;
   Arc 25 One 26;
   Arc 27 Silent 28;
   Arc 27 Silent 29;
   Arc 28 Silent 29;
   Arc 29 Silent 30;
   Arc 29 Silent 33;
   Arc 30 Silent 31;
   Arc 30 Silent 32;
   Arc 31 Silent 32;
   Arc 32 Silent 33;
   Arc 33 Silent 34;
   Arc 34 FailInit 35;
   Arc 34 LiveInit 37;
   Arc 35 Zero 36;
   Arc 37 Search 38]
  [7; 13; 21; 26; 36; 38].
Definition graph256 := CFG
  [Inlet; Inlet; Units; Units; Units; Units; Fail; Done; Units; Units; Units; Units; Fail; Done; Units; Units; Algebra; Algebra; Fail; Fail; Fail; Done; Prepare; Success; Success; Success; Done; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Prepare; Fail; Done; Gate; Gate; Gate; Gate; Gate; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Fail; Done; Pairs; Success; Done; Pairs; Pairs; Pairs; Pairs; Fail; Done; Pairs; Success; Done; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Pairs; Tail; Done]
  [Arc 0 Silent 1;
   Arc 1 Collect 2;
   Arc 2 Silent 3;
   Arc 2 Silent 4;
   Arc 3 Silent 4;
   Arc 4 Silent 15;
   Arc 5 UnitZero 6;
   Arc 5 Silent 8;
   Arc 6 Zero 7;
   Arc 8 Silent 9;
   Arc 8 Multi 15;
   Arc 9 Hit 10;
   Arc 9 Silent 11;
   Arc 10 Silent 15;
   Arc 11 Taken 12;
   Arc 11 Assign 14;
   Arc 12 Zero 13;
   Arc 14 Silent 15;
   Arc 15 Silent 5;
   Arc 15 ScanDone 16;
   Arc 16 Silent 17;
   Arc 16 NoEq 34;
   Arc 17 FailEq 18;
   Arc 17 LiveEq 22;
   Arc 18 Silent 19;
   Arc 18 Silent 20;
   Arc 19 Silent 20;
   Arc 20 Zero 21;
   Arc 22 Win 23;
   Arc 22 Silent 27;
   Arc 23 Silent 24;
   Arc 23 Silent 25;
   Arc 24 Silent 25;
   Arc 25 One 26;
   Arc 27 Silent 28;
   Arc 27 Silent 29;
   Arc 28 Silent 29;
   Arc 29 Silent 30;
   Arc 29 Silent 33;
   Arc 30 Silent 31;
   Arc 30 Silent 32;
   Arc 31 Silent 32;
   Arc 32 Silent 33;
   Arc 33 Silent 34;
   Arc 34 FailInit 35;
   Arc 34 NativeInit 37;
   Arc 35 Zero 36;
   Arc 37 Silent 38;
   Arc 37 Silent 41;
   Arc 38 Silent 39;
   Arc 38 Silent 41;
   Arc 39 Silent 40;
   Arc 39 Silent 41;
   Arc 40 Silent 41;
   Arc 41 Enter 42;
   Arc 41 Skip 82;
   Arc 42 Silent 80;
   Arc 43 Silent 75;
   Arc 44 Silent 45;
   Arc 44 Silent 46;
   Arc 45 Silent 75;
   Arc 46 Silent 74;
   Arc 47 FirstLost 48;
   Arc 47 FirstOK 55;
   Arc 48 ForceLost 49;
   Arc 48 Forced 51;
   Arc 49 Zero 50;
   Arc 51 Win 52;
   Arc 51 Silent 54;
   Arc 52 One 53;
   Arc 54 Silent 75;
   Arc 55 Silent 69;
   Arc 56 DoublyLost 57;
   Arc 56 Silent 64;
   Arc 57 ForceLost 58;
   Arc 57 Forced 60;
   Arc 58 Zero 59;
   Arc 60 Win 61;
   Arc 60 Silent 63;
   Arc 61 One 62;
   Arc 63 Silent 73;
   Arc 64 Silent 65;
   Arc 64 Silent 69;
   Arc 65 Silent 66;
   Arc 65 Silent 67;
   Arc 66 Silent 67;
   Arc 67 Learn 68;
   Arc 68 Silent 69;
   Arc 69 Silent 70;
   Arc 69 Silent 72;
   Arc 70 Silent 71;
   Arc 70 Silent 72;
   Arc 71 Silent 72;
   Arc 72 Silent 56;
   Arc 72 Drop 73;
   Arc 73 Silent 75;
   Arc 73 Silent 74;
   Arc 74 Silent 47;
   Arc 74 Silent 75;
   Arc 75 Silent 76;
   Arc 75 Silent 78;
   Arc 76 Silent 77;
   Arc 76 Silent 78;
   Arc 77 Silent 78;
   Arc 78 Silent 44;
   Arc 78 Silent 79;
   Arc 79 Silent 81;
   Arc 79 Silent 80;
   Arc 80 Silent 43;
   Arc 80 Silent 81;
   Arc 81 Leave 82;
   Arc 82 Search 83]
  [7; 13; 21; 26; 36; 50; 53; 59; 62; 83].
Definition program w := match w with A.Unified64=>graph64 | A.Unified128=>graph128 | _=>graph256 end.
Definition label g i := nth i (marks g) Inlet.
Definition tag_eq (x y:Tag) : {x=y}+{x<>y}.
Proof. decide equality. Defined.
Definition same x y := if tag_eq x y then true else false.
Lemma same_ok : forall x y, same x y=true -> x=y.
Proof. intros x y. unfold same. destruct (tag_eq x y); [auto|discriminate]. Qed.
Definition classes op : Tag*Tag :=
  match op with
  | Collect => (Inlet,Units)
  | UnitZero | Taken => (Units,Fail)
  | Multi | Hit | Assign => (Units,Units)
  | ScanDone => (Units,Algebra)
  | NoEq | LiveEq => (Algebra,Prepare)
  | FailEq => (Algebra,Fail)
  | FailInit => (Prepare,Fail)
  | LiveInit => (Prepare,Tail)
  | NativeInit => (Prepare,Gate)
  | Enter => (Gate,Pairs)
  | Skip => (Gate,Tail)
  | Leave => (Pairs,Tail)
  | ForceLost => (Pairs,Fail)
  | Search => (Tail,Done)
  | Zero => (Fail,Done)
  | One => (Success,Done)
  | _ => (Pairs,Pairs)
  end.
Definition fits x op y :=
  match op with
  | Silent => same x y
  | Win => same y Success
  | _ => same x (fst (classes op)) && same y (snd (classes op))
  end.
Definition check g :=
  same (label g 0) Inlet &&
    (forallb (fun e=>fits (label g (src e)) (action e) (label g (dst e))) (arcs g)
     && forallb (fun i=>same (label g i) Done) (finals g)).
Theorem checked : forall w, check (program w)=true.
Proof. intros []; reflexivity. Qed.

(* Each row is fetched once by the iterator. A physical population count
   can be expressed by filtering all bit positions in the current word. *)
Definition bits n (m:E.Word) := filter m (seq 0 n).
Definition bounded n (m:E.Word) := forall i,m i=true -> i<n.
Lemma count_by_positions : forall xs, NoDup xs -> forall m:E.Word,
  (forall i, In i xs <-> m i=true) -> L.Count m (length xs).
Proof.
  intros xs dist. induction dist as [|x xs absent d ih]; intros m exactness.
  - apply L.Zero. intros [i h]. exact (proj2 (exactness i) h).
  - apply (L.Inc m x). apply (proj1 (exactness x)). left. reflexivity.
    apply ih. intro i. unfold L.clear. destruct (Nat.eqb i x) eqn:e.
    + apply Nat.eqb_eq in e. subst i. split; [contradiction|discriminate].
    + apply Nat.eqb_neq in e. rewrite <-exactness. simpl.
      split; [auto|intros [bad|h]; congruence].
Qed.
Lemma pop : forall n m, bounded n m -> L.Count m (length (bits n m)).
Proof.
  intros n m range. apply count_by_positions.
  - apply NoDup_filter. apply seq_NoDup.
  - intro i. unfold bits. rewrite filter_In,in_seq. simpl.
    split. intros [_ h]. exact h. intros h. split. split. apply Nat.le_0_l.
    apply range. exact h. exact h.
Qed.

Inductive Store :=
| Raw (rows:B.Rows)
| Reading (rows:B.Rows) (q:S.DB) (remaining:B.Rows) (a:L.Reg)
| Working (rows:B.Rows) (q:S.DB) (s:E.State)
| Trial (rows:B.Rows) (s:E.State) (pc:P.PC)
| Failed | Output (value:bool).
Section Machine.
Variable extract:nat -> B.Rows -> B.Rows -> S.DB -> Prop.
Variable red:J.ReduceType.
Variable call:P.CallType.
Variable search:J.SearchType.
Variable n:nat.
Variable native:bool.
Definition test cs s i u := call n cs [] s (S.ask i u).
(* The two constructors for the second probe are split by the actual
   return bits. A learned row is appended without repeating the first call. *)
Inductive Step : Op -> Store -> Store -> Prop :=
| Quiet : forall d, Step Silent d d
| Derive : forall raw cs q, extract n raw cs q ->
    Step Collect (Raw raw) (Reading cs q cs (L.canonical X.blank))
| Empty : forall cs q c tail a, ~X.On (fst c) ->
    Step UnitZero (Reading cs q (c::tail) a) Failed
| Many : forall cs q c tail a k, bounded n (fst c) -> length (bits n (fst c))=S (S k) ->
    Step Multi (Reading cs q (c::tail) a) (Reading cs q tail a)
| Met : forall cs q c tail a, bounded n (fst c) -> length (bits n (fst c))=1 ->
    X.On (L.met a c) -> Step Hit (Reading cs q (c::tail) a) (Reading cs q tail a)
| Conflict : forall cs q c tail a, bounded n (fst c) -> length (bits n (fst c))=1 ->
    ~X.On (L.met a c) -> X.On (L.occupied a c) ->
    Step Taken (Reading cs q (c::tail) a) Failed
| Update : forall cs q c tail a, bounded n (fst c) -> length (bits n (fst c))=1 ->
    ~X.On (L.met a c) -> ~X.On (L.occupied a c) ->
    Step Assign (Reading cs q (c::tail) a) (Reading cs q tail (L.add_unit a c))
| EndRows : forall cs q a, Step ScanDone (Reading cs q [] a) (Working cs q (L.ghost a))
| Bypass : forall cs s, Step NoEq (Working cs [] s) (Working cs [] s)
| DeadReduction : forall cs q s, red n s q None -> Step FailEq (Working cs q s) Failed
| ContinueReduction : forall cs q s r, red n s q (Some r) ->
    Step LiveEq (Working cs q s) (Working cs q s)
| Accept : forall a, Step Win a (Output true)
| DeadInit : forall cs q s, call n cs q X.blank s None ->
    Step FailInit (Working cs q s) Failed
| StartUnified : forall cs q s a, native=false -> call n cs q X.blank s (Some a) ->
    Step LiveInit (Working cs q s) (Working cs q a)
| StartNative : forall cs q s a, native=true -> call n cs q X.blank s (Some a) ->
    Step NativeInit (Working cs q s) (Working cs q a)
| BeginPair : forall cs s, Step Enter (Working cs [] s) (Trial cs s P.Outer)
| SkipPair : forall cs q s, Step Skip (Working cs q s) (Working cs q s)
| DeadFirst : forall cs s i u, test cs s i u None ->
    Step FirstLost (Trial cs s P.Outer) (Trial cs s (P.Opposite i u))
| GoodFirst : forall cs s i u a, test cs s i u (Some a) ->
    Step FirstOK (Trial cs s P.Outer) (Trial cs s (P.More i u a))
| DeadBoth : forall cs s i u a j, test cs a j false None -> test cs a j true None ->
    Step DoublyLost (Trial cs s (P.More i u a)) (Trial cs s (P.Opposite i u))
| Append : forall cs s i u a j (z:bool) t, i<n -> j<n -> i<>j ->
    test cs a j false (if z then Some t else None) ->
    test cs a j true (if z then None else Some t) ->
    Step Learn (Trial cs s (P.More i u a))
         (Trial (cs++[MemoryLink.row2 i j u z]) s (P.More i u a))
| FinishTrial : forall cs s i u a, Step Drop (Trial cs s (P.More i u a)) (Trial cs s P.Outer)
| OtherDead : forall cs s i u, test cs s i (negb u) None ->
    Step ForceLost (Trial cs s (P.Opposite i u)) Failed
| OtherLive : forall cs s i u t, test cs s i (negb u) (Some t) ->
    Step Forced (Trial cs s (P.Opposite i u)) (Trial cs t P.Outer)
| PairDone : forall cs s, Step Leave (Trial cs s P.Outer) (Working cs [] s)
| Returned : forall cs q s last, search n cs native q s last ->
    Step Search (Working cs q s) (Output false)
| Won : forall cs q s, Step Search (Working cs q s) (Output true)
| Write0 : Step Zero Failed (Output false)
| Write1 : Step One (Output true) (Output true).
Inductive Path (g:Graph) : nat -> Store -> bool -> Prop :=
| Stop : forall i b, In i (finals g) -> Path g i (Output b) b
| Next : forall e a d b, In e (arcs g) -> Step (action e) a d ->
    Path g (dst e) d b -> Path g (src e) a b.

Definition suffix := if native then [J.PairLoop;J.TailCall] else [J.TailCall].
Variable high:J.SearchType.
Definition run := J.Exec red L.Units call high n native.
Definition setup := J.Initialize::suffix.
Definition algebra := J.TryAlgebra::setup.
Definition Need tag d :=
  match tag,d with
  | Inlet,Raw raw => run (J.Derive::J.UnitLoop::algebra) raw [] X.blank
  | Units,Reading cs q rest a =>
        exists z, L.UnitLoop rest a z /\
        match z with None=>True | Some u=>run algebra cs q (L.ghost u) end
  | Algebra,Working cs q s => run algebra cs q s
  | Prepare,Working cs q s => run setup cs q s
  | Gate,Working cs q s => run [J.PairLoop;J.TailCall] cs q s
  | Pairs,Trial cs s pc => exists z, P.Code call n cs s pc z /\
       match z with None=>True | Some (ds,t)=>run [J.TailCall] ds [] t end
  | Tail,Working cs q s => run [J.TailCall] cs q s
  | Fail,Failed => True
  | Done,Output b => b=false
  | _,_ => False
  end.
Hypothesis recursive_ok : forall cs q s last, search n cs native q s last -> high n cs native q s last.
Hypothesis scan_ok : forall raw cs q, extract n raw cs q -> MemoryLink.Log n raw cs q.
Lemma bitcount : forall m k, bounded n m -> length (bits n m)=k -> L.Count m k.
Proof. intros m k h <-. apply pop. exact h. Qed.
Lemma backward : forall op a b, Step op a b -> forall x y, fits x op y=true ->
   Need y b -> Need x a.
Proof.
  intros op a b step. destruct step; intros x y checkXY later.
  { apply same_ok in checkXY. subst y. exact later. }
  all: try (change (same y Success=true) in checkXY; apply same_ok in checkXY; subst y; contradiction).
  all: cbn [fits classes fst snd] in checkXY; apply andb_true_iff in checkXY;
    destruct checkXY as [hx hy]; apply same_ok in hx; apply same_ok in hy;
    subst x; subst y; cbn [Need] in *.
  - destruct later as [z [units tail]].
    exists cs,q. split. exact (scan_ok _ _ _ H).
    exists (L.project z). split. exists z. split. exact units. reflexivity.
    destruct z; exact tail.
  - exists None. split. apply L.NoBits. exact H. exact I.
  - destruct later as [z [go done]]. exists z. split.
    eapply L.Multiple. exact (bitcount _ _ H H0). exact go. exact done.
  - destruct later as [z [go done]]. exists z. split.
    apply L.Satisfied. exact (bitcount _ _ H H0). exact H1. exact go. exact done.
  - exists None. split. apply L.Taken. exact (bitcount _ _ H H0). exact H1. exact H2. exact I.
  - destruct later as [z [go done]]. exists z. split.
    apply L.Assign. exact (bitcount _ _ H H0). exact H1. exact H2. exact go. exact done.
  - exists (Some a). split. constructor. exact later.
  - left. split. reflexivity. exact later.
  - right. exists None. split. exact H. exact I.
  - right. exists (Some r). split. exact H. exact later.
  - exists None. split. exact H. exact I.
  - exists (Some a). split. exact H0. unfold suffix. rewrite H. exact later.
  - exists (Some a). split. exact H0. unfold suffix. rewrite H. exact later.
  - right. split. reflexivity. exact later.
  - left. exact later.
  - destruct later as [z [p h]]. exists z. split.
    eapply P.Start. eapply P.NoFirst. exact H. exact p. exact h.
  - destruct later as [z [p h]]. exists z. split.
    eapply P.Start. eapply P.FirstOK. exact H. exact p. exact h.
  - destruct later as [z [p h]]. exists z. split.
    eapply P.BothFail. exact H. exact H0. exact p. exact h.
  - destruct later as [o [p h]]. exists o. split.
    eapply P.Push. exact H. exact H0. exact H1. exact H2. exact H3. exact p. exact h.
  - destruct later as [z [p h]]. exists z. split. apply P.Drop. exact p. exact h.
  - exists None. split. apply P.Conflict. exact H. exact I.
  - destruct later as [z [p h]]. exists z. split. eapply P.ForceOther. exact H. exact p. exact h.
  - exists (Some (cs,s)). split. apply P.Done. exact later.
  - exists last. exact (recursive_ok _ _ _ _ H).
  - discriminate.
  - exact I.
  - discriminate.
Qed.
Lemma path_ok : forall g, check g=true -> forall i d b, Path g i d b -> b=false -> Need (label g i) d.
Proof.
  intros g cert i d b path. unfold check in cert. repeat rewrite andb_true_iff in cert.
  destruct cert as [_ [edges endings]]. induction path as [i b r|e a d b m st p ih]; intros neg.
  - rewrite (same_ok _ _ (proj1 (forallb_forall _ _) endings i r)). exact neg.
  - exact (backward _ _ _ st _ _ (proj1 (forallb_forall _ _) edges e m) (ih neg)).
Qed.
Theorem from_entry : forall g raw, check g=true -> Path g 0 (Raw raw) false ->
  J.Exec red L.Units call high n native (J.code native) raw [] X.blank.
Proof.
  intros g raw cert path.
  pose proof (path_ok g cert 0 _ _ path eq_refl) as p.
  unfold check in cert. apply andb_true_iff in cert. destruct cert as [c _].
  rewrite (same_ok _ _ c) in p. cbn [Need] in p.
  assert (code:J.code native = J.Derive::J.UnitLoop::algebra).
  { unfold algebra,setup,suffix. destruct native; reflexivity. }
  rewrite code. exact p.
Qed.
End Machine.
Print Assumptions checked.
Print Assumptions pop.
Print Assumptions backward.
Print Assumptions from_entry.
End SolveBridge.

(* Composition for public calls with a normal checker decline. The
   interpreter and graph semantics are explicit. No C++ or Python execution
   semantics is built into Coq. See README.md for the unproved simulation. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module ExecutionBridge.
Module U := ProductionLink.
Module A := NegativeApi.
Module N := NativeRewrite.
Module B := FallbackUnsat.
Module W := WitnessRef.
Module K := PackingLink.
Module D := SourceDispatch.
Module C := ByteBridge.
Module G := SolveBridge.
Module H := LoaderBridge.
Local Opaque C.cap.
Definition stack n cs native q s last :=
  StackBridge.Exec n (U.call n cs) (RankBridge.Stop cs) (RepairBridge.Commit n cs)
    native 0 q s false last.
Lemma recursive : forall n cs native q s last,
   stack n cs native q s last -> U.search n cs native q s last.
Proof.
  intros n cs native q s last h.
  exact (StackBridge.refines_with n (U.call n cs) (RankBridge.Stop cs)
    (RepairBridge.Commit n cs) (U.call n cs) (U.exit cs) (U.commit n cs)
    (fun _ _ _ _ h=>h) (RankBridge.stops cs) (RepairBridge.commits n cs)
    native 0 q s false last h).
Qed.
Definition solve w raw b :=
  G.Path ExtractBridge.Scan ReduceLink.Exec U.call stack (U.width w) (U.native w)
     (G.program w) 0 (G.Raw raw) b.
Theorem engine : forall w raw, solve w raw false -> U.Engine w raw.
Proof.
  intros w raw h.
  exact (G.from_entry ExtractBridge.Scan ReduceLink.Exec U.call stack
     (U.width w) (U.native w) U.search
     (fun cs => recursive (U.width w) cs (U.native w))
     (ExtractBridge.extraction (U.width w)) (G.program w) raw (G.checked w) h).
Qed.

(* Pack the same rows that the loader consumes. The list cursor and
   memory evolve together. No promise of an encoded vector is required. *)
Definition limbs w := match w with A.Unified64=>1 | A.Unified128=>2 | _=>4 end.
Definition direct (w:A.Build) (outer_list:bool) :=
  match w with A.NativeFast=>outer_list | _=>false end.
Inductive Writes (k:nat) (cpp:bool) :
   N.Formula -> nat -> K.Memory -> nat -> K.Memory -> Prop :=
| Empty : forall i m, Writes k cpp [] i m i m
| Write : forall c cs i m j z,
   Writes k cpp cs (S i) (K.emit 64 k cpp m i c) j z ->
   Writes k cpp (c::cs) i m j z.
Theorem written : forall k cpp f i m j z, Writes k cpp f i m j z ->
    j=length f+i /\ z=K.fill 64 k cpp m i f.
Proof.
  intros k cpp f i m j z tr. induction tr as [i m|c cs i m j z tr [len mem]].
  - split; reflexivity.
  - split. simpl. rewrite Nat.add_succ_r in len. exact len. exact mem.
Qed.
Lemma can_write : forall k cpp f i m,
   Writes k cpp f i m (length f+i) (K.fill 64 k cpp m i f).
Proof.
  intros k cpp f. induction f as [|c cs ih]; intros i m.
  - constructor.
  - simpl. rewrite <-Nat.add_succ_r. apply Write. apply ih.
Qed.
Definition service w (outer_list:bool) g reply :=
  exists count m,
    Writes (limbs w) (direct w outer_list) g 0 K.clear count m /\
    H.Run W.Packed w count (K.load 64 (limbs w) m) (solve w) reply.
Theorem service_refines : forall w outer_list g, Forall (K.Normal (U.width w)) g ->
    service w outer_list g A.UNSAT -> U.Service w g A.UNSAT.
Proof.
  intros w ol g norm [count [m [writes path]]].
  destruct (written _ _ _ _ _ _ _ writes) as [len mem]. rewrite Nat.add_0_r in len.
  destruct (H.every_unsat W.Packed w count (K.load 64 (limbs w) m) (solve w) path)
     as [false_run pub].
  rewrite H.readback_exact in false_run.
  subst count m.
  exists (K.readback 64 (limbs w) (K.fill 64 (limbs w) (direct w ol) K.clear 0 g)
             0 (length g)),(Some false).
  split.
  - exists (limbs w),(direct w ol). split.
    + destruct w; simpl; auto.
    + split. destruct w; apply Nat.le_refl. split. exact norm. reflexivity.
  - split. exact pub. apply engine. exact false_run.
Qed.
Definition invoke (ol:bool) (w:A.Build) (n:nat) (f:N.Formula) (trace:bool) reply :=
  match w with
  | A.NativeAdapter => exists g, AdapterLink.Run n f g /\ service w ol g reply
  | _ => service w ol f reply
  end.
Lemma widen : forall l r f, l<=r -> Forall (K.Normal l) f -> Forall (K.Normal r) f.
Proof.
  intros l r f le h. induction h as [|c cs [range nodup] ok ih].
  - constructor.
  - constructor. split.
    + unfold K.Bound in *. eapply Forall_impl; [|exact range].
      intros x lt. exact (Nat.lt_le_trans _ _ _ lt le).
    + exact nodup.
    + exact ih.
Qed.
Lemma backend : forall ol w n f trace,
  n<=U.width w -> Forall (K.Normal n) f -> invoke ol w n f trace A.UNSAT ->
  U.Backend w n f A.UNSAT.
Proof.
  intros ol w n f trace le norm run.
  pose proof (widen _ _ _ le norm) as fit. destruct w.
  - exact (service_refines A.Unified64 ol f fit run).
  - exact (service_refines A.Unified128 ol f fit run).
  - exact (service_refines A.NativeFast ol f fit run).
  - destruct run as [g [adapter srv]]. exists g. split. exact adapter.
    exact (service_refines A.NativeAdapter ol g
       (widen _ _ _ le (AdapterBridge.normal n f g adapter)) srv).
Qed.
Lemma selection : forall w n flag, C.select (U.native w) flag n=w ->
   n<=D.limit_for (U.policy w) -> n<=U.width w.
Proof.
  intros w n flag route limit. destruct w.
  - change ((if 64 <? n then A.Unified128 else A.Unified64)=A.Unified64) in route.
    destruct (64 <? n) eqn:e. discriminate. apply Nat.ltb_ge in e. exact e.
  - exact limit.
  - exact limit.
  - exact limit.
Qed.
Definition Run w n f ol warm flag :=
  Forall (K.Normal n) f /\ C.Run (invoke ol) w n f warm flag A.UNSAT.
Theorem projected : forall w n f ol warm flag,
   Run w n f ol warm flag ->
   forall enabled cpp py start,
   fst (D.choose N.Formula A.Reply f n enabled cpp py start)=None ->
   U.Execution w n C.cap f enabled warm flag cpp py A.UNSAT start.
Proof.
  intros w n f ol warm flag [normal path] enabled cpp py start decline.
  destruct (C.bounds _ _ _ _ _ _ _ path) as [lo [hi size]].
  pose proof (selection _ _ _ (C.routing _ _ _ _ _ _ _ path) hi) as width.
  pose proof (C.forwarded _ _ _ _ _ _ path) as called.
  split. exact lo. split. exact hi. split. exact size. split. exact decline. split.
  - exact (backend ol w n f _ width normal called).
  - unfold U.Returned.
    destruct (D.answer_origin N.Formula A.Reply f n (length f) C.cap enabled warm flag
      cpp py A.UNSAT (U.policy w) start (fun _ => conj lo (conj hi size))) as [log answer].
    rewrite decline in answer. exists log. exact answer.
Qed.
Theorem no_false_unsat : forall w n f ol warm flag, Run w n f ol warm flag -> ~N.sat f.
Proof.
  intros w n f ol warm flag path.
  exact (U.sound_after_decline w n C.cap f false warm flag None None A.UNSAT []
     (projected w n f ol warm flag path false None None [] eq_refl)).
Qed.
Print Assumptions recursive.
Print Assumptions engine.
Print Assumptions written.
Print Assumptions service_refines.
Print Assumptions backend.
Print Assumptions projected.
Print Assumptions no_false_unsat.
End ExecutionBridge.
(* LockLab 07. Append to the unmodified LockLab07Execution.v.
   This is a characterization of membership in the existing execution
   relation. No meaning of a deployed execution is postulated here. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module EngineCriterion.
Module E := ExecutionBridge.
Module A := NegativeApi.
Module P := ProductionLink.
Module N := NativeRewrite.
Module C := ByteBridge.
Module D := SourceDispatch.
Module K := PackingLink.
Module H := LoaderBridge.
Module W := WitnessRef.
Local Opaque C.cap.

Definition buffer (w:A.Build) (ol:bool) (g:N.Formula) :=
  K.fill 64 (E.limbs w) (E.direct w ol) K.clear 0 g.
Definition rows (w:A.Build) (ol:bool) (g:N.Formula) :=
  K.readback 64 (E.limbs w) (buffer w ol g) 0 (length g).
Definition rejects w ol g := E.solve w (rows w ol g) false.

Theorem service_iff : forall w ol g,
  E.service w ol g A.UNSAT <-> rejects w ol g.
Proof.
  intros w ol g. split.
  - intros [count [m [writes path]]].
    destruct (E.written _ _ _ _ _ _ _ writes) as [len mem].
    rewrite Nat.add_0_r in len. subst count. subst m.
    destruct (H.every_unsat W.Packed w (length g)
      (K.load 64 (E.limbs w) (buffer w ol g)) (E.solve w) path) as [call pub].
    rewrite H.readback_exact in call. exact call.
  - intro h. exists (length g), (buffer w ol g). split.
    + pose proof (E.can_write (E.limbs w) (E.direct w ol) g 0 K.clear) as wr.
      rewrite Nat.add_0_r in wr. exact wr.
    + apply (H.false_reachable W.Packed w (length g)
        (K.load 64 (E.limbs w) (buffer w ol g)) (E.solve w)).
      rewrite H.readback_exact. exact h.
Qed.

Definition accepted_input (w:A.Build) n (f:N.Formula) flag :=
  Forall (K.Normal n) f /\
  C.select (P.native w) flag n = w /\
  (1<=n /\ n<=D.limit_for (P.policy w) /\ length f<=C.cap).

Definition engine_case (w:A.Build) n (f:N.Formula) ol :=
  match w with
  | A.NativeAdapter => exists g, AdapterLink.Run n f g /\ rejects w ol g
  | _ => rejects w ol f
  end.

Theorem invocation_iff : forall w n f ol trace,
  E.invoke ol w n f trace A.UNSAT <-> engine_case w n f ol.
Proof.
  intros w n f ol trace. destruct w.
  - exact (service_iff A.Unified64 ol f).
  - exact (service_iff A.Unified128 ol f).
  - exact (service_iff A.NativeFast ol f).
  - split.
    + intros [g [link run]]. exists g. split. exact link.
      exact (proj1 (service_iff A.NativeAdapter ol g) run).
    + intros [g [link run]]. exists g. split. exact link.
      exact (proj2 (service_iff A.NativeAdapter ol g) run).
Qed.

Theorem run_iff : forall w n f ol warm flag,
  E.Run w n f ol warm flag <->
  accepted_input w n f flag /\ engine_case w n f ol.
Proof.
  intros w n f ol warm flag. unfold E.Run.
  rewrite (C.exact_run (E.invoke ol) w n f warm flag A.UNSAT).
  rewrite (invocation_iff w n f ol (if P.native w then false else flag)).
  unfold accepted_input. split.
  - intros [norm [sel [limits run]]]. exact (conj (conj norm (conj sel limits)) run).
  - intros [[norm [sel limits]] run]. exact (conj norm (conj sel (conj limits run))).
Qed.

Theorem cache_iff : forall w n f ol warm warm' flag,
  E.Run w n f ol warm flag <-> E.Run w n f ol warm' flag.
Proof.
  intros w n f ol warm warm' flag.
  rewrite (run_iff w n f ol warm flag), (run_iff w n f ol warm' flag).
  split; trivial.
Qed.

Theorem trace_iff : forall w n f ol warm t t',
  P.native w = false ->
  (E.Run w n f ol warm t <-> E.Run w n f ol warm t').
Proof.
  intros w n f ol warm t t' na.
  rewrite (run_iff w n f ol warm t), (run_iff w n f ol warm t').
  unfold accepted_input. rewrite na. split; trivial.
Qed.

Theorem engine_sound : forall w n f ol flag,
  accepted_input w n f flag -> engine_case w n f ol -> ~ N.sat f.
Proof.
  intros w n f ol flag domain run.
  exact (E.no_false_unsat w n f ol false flag
    (proj2 (run_iff w n f ol false flag) (conj domain run))).
Qed.

(* X and actual are arbitrary. No instance for a real runtime is assumed. *)
Section Criterion.
Variable X : Type.
Variable actual : X -> Prop.
Variable build : X -> A.Build.
Variable count : X -> nat.
Variable input : X -> N.Formula.
Variables outer cached option_bit : X -> bool.
Definition target := forall e, actual e ->
  E.Run (build e) (count e) (input e) (outer e) (cached e) (option_bit e).
Definition domain := forall e, actual e ->
  accepted_input (build e) (count e) (input e) (option_bit e).
Definition residual := forall e, actual e ->
  engine_case (build e) (count e) (input e) (outer e).
Theorem exact_obligations : target <-> domain /\ residual.
Proof.
  split.
  - intros cover. split.
    + intros e a. exact (proj1 (proj1 (run_iff _ _ _ _ _ _) (cover e a))).
    + intros e a. exact (proj2 (proj1 (run_iff _ _ _ _ _ _) (cover e a))).
  - intros [well neg] e a. apply (proj2 (run_iff _ _ _ _ _ _)).
    exact (conj (well e a) (neg e a)).
Qed.
Theorem excludes : domain -> residual ->
  forall e, actual e -> ~ N.sat (input e).
Proof.
  intros well neg e a.
  exact (engine_sound _ _ _ _ _ (well e a) (neg e a)).
Qed.
End Criterion.
Print Assumptions service_iff.
Print Assumptions invocation_iff.
Print Assumptions run_iff.
Print Assumptions cache_iff.
Print Assumptions trace_iff.
Print Assumptions engine_sound.
Print Assumptions exact_obligations.
Print Assumptions excludes.
End EngineCriterion.
(* A finite watch-list construction for the definitions of Paper 07.
   A word is a function on natural positions. An add loop removes one
   set bit at a time. Any choice of a set bit is allowed here, so the
   result also holds for remove-lowest-first. *)
Require Import Coq.Lists.List Coq.Arith.PeanoNat Coq.Bool.Bool.
Import ListNotations.
Module WatchRefinement.
Module L := ExtendLink.
Module E := ExtendProof.
Module X := NegativeExtend.

Definition erase (m:E.Word) (j:nat) : E.Word :=
  fun i => if Nat.eqb i j then false else m i.

Inductive Drain (c:X.Clause) : E.Word -> L.Array -> L.Array -> Prop :=
| Done : forall m u, (forall i, m i = false) -> Drain c m u u
| Pop : forall m u z j, m j = true ->
    Drain c (erase m j) (L.append u j (snd c j) c) z -> Drain c m u z.

Inductive Built : list X.Clause -> L.Array -> Prop :=
| Start : Built [] (fun _ => [])
| Insert : forall cs c u z, Built cs u -> Drain c (fst c) u z ->
    Built (cs ++ [c]) z.

Theorem projects_step : forall c m u z, Drain c m u z ->
  exists keys, L.Pushes c keys u z.
Proof.
  intros c m u z tr. induction tr as [m u empty|m u z j bit d [keys ih]].
  - exists []. constructor.
  - exists (j::keys). constructor. exact ih.
Qed.

Theorem projects : forall cs u, Built cs u -> L.Load cs u.
Proof.
  intros cs u tr. induction tr as [|cs c u z h ih d].
  - constructor.
  - destruct (projects_step _ _ _ _ d) as [keys step].
    exact (L.Add cs c keys u z ih step).
Qed.

Theorem slot : forall c m u z, Drain c m u z ->
  forall i b, z (L.addr i b) =
  if andb (m i) (Bool.eqb (snd c i) b)
  then u (L.addr i b) ++ [c] else u (L.addr i b).
Proof.
  intros c m u z d. induction d as [m u empty|m u z j bit rest ih]; intros i b.
  - rewrite empty. reflexivity.
  - rewrite ih. unfold erase,L.append. rewrite L.addr_equal.
    destruct (Nat.eq_dec i j) as [eq|neq].
    + subst j. rewrite Nat.eqb_refl,bit. reflexivity.
    + rewrite (proj2 (Nat.eqb_neq i j) neq).
      rewrite (proj2 (Nat.eqb_neq j i) (not_eq_sym neq)). reflexivity.
Qed.

Definition tag i b (c:X.Clause) :=
  andb (fst c i) (Bool.eqb (snd c i) b).
Definition Exact (cs:list X.Clause) (z:L.Array) :=
  forall i b, z (L.addr i b) = filter (tag i b) cs.

Theorem ordered : forall cs z, Built cs z -> Exact cs z.
Proof.
  intros cs z run. induction run as [|cs c u z h ih d].
  - intros i b. reflexivity.
  - intros i b. rewrite filter_app, (slot _ _ _ _ d), (ih i b).
    cbn [filter]. unfold tag. destruct (andb (fst c i) (Bool.eqb (snd c i) b)).
    + reflexivity.
    + rewrite app_nil_r. reflexivity.
Qed.

Theorem unique_slots : forall cs u z, Built cs u -> Built cs z ->
  forall i b, u (L.addr i b) = z (L.addr i b).
Proof.
  intros cs u z a b i sign.
  rewrite (ordered _ _ a i sign),(ordered _ _ b i sign). reflexivity.
Qed.

Lemma realize : forall keys, NoDup keys -> forall (m:E.Word),
  (forall i, In i keys <-> m i=true) ->
  forall c u, exists z, Drain c m u z.
Proof.
  intros keys unique. induction unique as [|j keys fresh rest ih].
  - intros m spec c u. exists u. constructor.
    intro i. destruct (m i) eqn:h.
    + exfalso. exact (proj2 (spec i) h).
    + reflexivity.
  - intros m spec c u.
    assert (bit:m j=true). { apply (proj1 (spec j)). left. reflexivity. }
    assert (small:forall i, In i keys <-> erase m j i=true).
    { intro i. unfold erase. destruct (Nat.eqb i j) eqn:e.
      - apply Nat.eqb_eq in e. subst i. split; [contradiction|discriminate].
      - apply Nat.eqb_neq in e. rewrite <- (spec i). simpl.
        split; [auto|intros [bad|ok]; congruence]. }
    destruct (ih (erase m j) small c (L.append u j (snd c j) c)) as [z d].
    exists z. exact (Pop c m u z j bit d).
Qed.

Definition Fits width (c:X.Clause) := forall i, fst c i=true -> i<width.
Theorem realizable : forall width cs,
  Forall (Fits width) cs -> exists z, Built cs z.
Proof.
  intros width cs. induction cs using rev_ind.
  - intro. exists (fun _ => []). constructor.
  - intro all. apply Forall_app in all. destruct all as [pre last].
    inversion last as [|a l fits tl]; subst.
    destruct (IHcs pre) as [u before].
    set (keys:=filter (fst x) (seq 0 width)).
    assert (nd:NoDup keys). { unfold keys. apply NoDup_filter. apply seq_NoDup. }
    assert (spec:forall i, In i keys <-> fst x i=true).
    { intro i. unfold keys. rewrite filter_In,in_seq.
      split. intros [_ b]. exact b. intro b.
      split. split. apply Nat.le_0_l. exact (fits i b). exact b. }
    destruct (realize keys nd (fst x) spec x u) as [z sweep].
    exists z. exact (Insert cs x u z before sweep).
Qed.

Theorem model_allows_empty : forall cs, L.Load cs (fun _ => []).
Proof.
  intro cs. induction cs using rev_ind.
  - constructor.
  - exact (L.Add cs x [] (fun _ => []) (fun _ => []) IHcs
      (L.StopPush x (fun _ => []))).
Qed.

Theorem strict : forall cs, (exists c i, In c cs /\ fst c i=true) ->
  L.Load cs (fun _ => []) /\ ~ Built cs (fun _ => []).
Proof.
  intros cs [c [i [mem bit]]]. split. apply model_allows_empty. intro h.
  pose proof (ordered _ _ h i (snd c i)) as empty.
  assert (inside: In c (filter (tag i (snd c i)) cs)).
  { apply filter_In. split. exact mem. change (andb (fst c i) (Bool.eqb (snd c i) (snd c i)) = true). rewrite bit.
    destruct (snd c i); reflexivity. }
  rewrite <-empty in inside. exact inside.
Qed.

Print Assumptions projects.
Print Assumptions ordered.
Print Assumptions unique_slots.
Print Assumptions realizable.
Print Assumptions model_allows_empty.
Print Assumptions strict.
End WatchRefinement.
