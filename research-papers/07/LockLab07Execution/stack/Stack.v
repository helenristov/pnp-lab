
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

