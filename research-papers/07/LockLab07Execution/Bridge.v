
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
