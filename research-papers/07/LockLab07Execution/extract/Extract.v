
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
