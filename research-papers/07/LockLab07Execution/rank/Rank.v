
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
