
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
