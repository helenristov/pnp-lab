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
