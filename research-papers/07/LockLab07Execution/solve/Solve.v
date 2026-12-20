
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
