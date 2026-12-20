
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
