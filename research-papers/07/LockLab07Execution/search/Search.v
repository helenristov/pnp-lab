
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
