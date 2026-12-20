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
