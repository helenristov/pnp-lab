
(* Loader, vector and callback on the same pre-optimization control flow.
   All other tests over data are free choices. The counter test is exact. *)
Require Import Coq.Arith.PeanoNat Coq.Lists.List Coq.Bool.Bool.
Import ListNotations.
Module LoaderBridge.
Module R := ReturnLink.
Module A := NegativeApi.
Module W := WitnessPath.
Module P := PackingLink.
Import R.
Inductive Event := Idle | Reset | Enter | Leave | Fetch | Append | Increment | Invoke.
Inductive Stage := Before | TestI | Body | Holding | Pushed | Full | After.
Definition instruction (w:A.Build) (s t:PC) := match w with
| A.Unified64 => match s,t with
  | L43,L44 => Reset
  | L59,L60 => Fetch
  | L85,L86 => Append
  | L87,L88 => Increment
  | L89,L45 => Enter
  | L89,L90 => Leave
  | L92,L93 => Invoke
  | _,_ => Idle end
| A.Unified128 => match s,t with
  | L43,L44 => Reset
  | L79,L80 => Fetch
  | L105,L106 => Append
  | L107,L108 => Increment
  | L109,L45 => Enter
  | L109,L110 => Leave
  | L112,L113 => Invoke
  | _,_ => Idle end
| A.NativeFast | A.NativeAdapter => match s,t with
  | L49,L50 => Reset
  | L67,L68 => Fetch
  | L109,L110 => Append
  | L117,L118 => Increment
  | L119,L51 => Enter
  | L119,L120 => Leave
  | L123,L124 => Invoke
  | _,_ => Idle end
end.
Definition stage (w:A.Build) (p:PC) := match w with
| A.Unified64 => match p with
  | L44 | L88 | L89 => TestI
  | L45 | L46 | L47 | L48 | L49 | L50 | L51 | L52 | L53 | L54 | L55 | L56 => Body
  | L57 | L58 | L59 => Body
  | L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 | L69 | L70 | L71 => Holding
  | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 | L80 | L81 | L82 | L83 => Holding
  | L84 | L85 => Holding
  | L86 | L87 => Pushed
  | L90 | L91 | L92 => Full
  | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 | L104 => After
  | L105 | L106 | L107 | L108 | L109 | L110 | L111 | L112 | L113 | L114 | L115 | L116 => After
  | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 => After
  | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 => After
  | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 => After
  | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 => After
  | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 => After
  | L177 | L178 | L179 | L180 | L181 => After
  | _ => Before end
| A.Unified128 => match p with
  | L44 | L108 | L109 => TestI
  | L45 | L46 | L47 | L48 | L49 | L50 | L51 | L52 | L53 | L54 | L55 | L56 => Body
  | L57 | L58 | L59 | L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 => Body
  | L69 | L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 => Body
  | L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 | L90 | L91 => Holding
  | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 => Holding
  | L104 | L105 => Holding
  | L106 | L107 => Pushed
  | L110 | L111 | L112 => Full
  | L113 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 => After
  | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 => After
  | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 => After
  | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 => After
  | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 => After
  | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 => After
  | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 => After
  | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 => After
  | _ => Before end
| A.NativeFast | A.NativeAdapter => match p with
  | L50 | L118 | L119 => TestI
  | L51 | L52 | L53 | L54 | L55 | L56 | L57 | L58 | L59 | L60 | L61 | L62 => Body
  | L63 | L64 | L65 | L66 | L67 => Body
  | L68 | L69 | L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 => Holding
  | L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 | L90 | L91 => Holding
  | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 => Holding
  | L104 | L105 | L106 | L107 | L108 | L109 => Holding
  | L110 | L111 | L112 | L113 | L114 | L115 | L116 | L117 => Pushed
  | L120 | L121 | L122 | L123 => Full
  | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 => After
  | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 => After
  | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 => After
  | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 => After
  | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 => After
  | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 => After
  | L196 | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 => After
  | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 => After
  | L220 | L221 | L222 | L223 | L224 | L225 | L226 | L227 | L228 => After
  | _ => Before end
end.
Definition guard_pc (w:A.Build) := match w with
| A.Unified64 => L89
| A.Unified128 => L109
| A.NativeFast | A.NativeAdapter => L119
end.
Definition pre_size (w:A.Build) := match w with
| A.Unified64 => 43
| A.Unified128 => 43
| A.NativeFast | A.NativeAdapter => 49
end.
Definition loop_size (w:A.Build) := match w with
| A.Unified64 => 31
| A.Unified128 => 51
| A.NativeFast | A.NativeAdapter => 53
end.

Definition transition p e :=
   match e with
   | Idle => Some p
   | Reset => match p with Before => Some TestI | _ => None end
   | Enter => match p with TestI => Some Body | _ => None end
   | Leave => match p with TestI => Some Full | _ => None end
   | Fetch => match p with Body => Some Holding | _ => None end
   | Append => match p with Holding => Some Pushed | _ => None end
   | Increment => match p with Pushed => Some TestI | _ => None end
   | Invoke => match p with Full => Some After | _ => None end
   end.
Definition action w e := instruction w (src e) (dst e).
Definition stage_dec : forall p q:Stage, {p=q}+{p<>q}.
Proof. decide equality. Defined.
Definition legal w e :=
  match transition (stage w (src e)) (action w e) with
  | Some p => if stage_dec p (stage w (dst e)) then
       match ins e,action w e with
       | Call,Invoke => true | Call,_ | _,Invoke => false | _,_ => true end
     else false
  | None => false
  end.
Theorem checked : forall w, forallb (legal w) (edges (code w)) = true.
Proof. intros []; reflexivity. Qed.
Lemma compatible : forall w e, In e (edges (code w)) ->
  transition (stage w (src e)) (action w e)=Some (stage w (dst e)) /\
  (ins e=Call -> action w e=Invoke).
Proof.
  intros w e mem. pose proof (proj1 (forallb_forall _ _) (checked w) _ mem) as ok.
  unfold legal in ok. destruct (transition _ _) as [p|]; [|discriminate].
  destruct (stage_dec _ _) as [eq|]; [|discriminate].
  split. rewrite eq. reflexivity.
  intro hit. rewrite hit in ok. destruct (action w e); try discriminate; reflexivity.
Qed.

Section Buffer.
Variable T:Type.
Variable w:A.Build.
Variable count:nat.
Variable read:nat -> T.
Variable engine:list T -> bool -> Prop.
Record State := Mem { i:nat; pending:option T; rows:list T }.
Definition blank := Mem 0 None [].
(* Calls pass exactly the current vector. Reading and appending are separate.
   No length invariant is imposed on the vector. *)
Inductive Move (b:bool) : Event -> State -> State -> Prop :=
| Still : forall s, Move b Idle s s
| Clear : forall j t xs, Move b Reset (Mem j t xs) (Mem 0 None xs)
| Yes : forall s, i s < count -> Move b Enter s s
| No : forall s, count<=i s -> Move b Leave s s
| Read : forall j t xs, Move b Fetch (Mem j t xs) (Mem j (Some (read j)) xs)
| Add : forall j t xs, Move b Append (Mem j (Some t) xs) (Mem j None (xs++[t]))
| Next : forall j t xs, Move b Increment (Mem j t xs) (Mem (S j) t xs)
| Use : forall s, engine (rows s) b -> Move b Invoke s s.
Inductive Path (b:bool) : PC -> Registers -> State -> Prop :=
| First : Path b (entry (code w)) empty blank
| Handler : Path b (handler (code w)) empty blank
| Go : forall e r s r' s', In e (edges (code w)) ->
    Path b (src e) r s -> Step b r (ins e) r' ->
    Move b (action w e) s s' -> Path b (dst e) r' s'.
Definition Run (answer:A.Reply) :=
  exists b pc r s z, Path b pc r s /\ In pc (returns (code w)) /\
    result r=Some z /\ python w z=answer.

Definition prefix j := map read (seq 0 j).
Definition inv b p s :=
  match p with
  | Before => rows s=[]
  | TestI => rows s=prefix (i s) /\ i s<=count
  | Body => rows s=prefix (i s) /\ i s<count
  | Holding => rows s=prefix (i s) /\ i s<count /\ pending s=Some (read (i s))
  | Pushed => rows s=prefix (S (i s)) /\ i s<count
  | Full => rows s=prefix count
  | After => rows s=prefix count /\ engine (prefix count) b
  end.
Lemma nextprefix : forall j, prefix (S j) = prefix j ++ [read j].
Proof.
  intro j. unfold prefix. replace (S j) with (j+1) by (rewrite Nat.add_1_r;reflexivity).
  rewrite seq_app,map_app. reflexivity.
Qed.
Lemma preserve : forall b p q ev s t, Move b ev s t ->
  transition p ev=Some q -> inv b p s -> inv b q t.
Proof.
  intros b p q ev s t step valid h.
  destruct step as [s|j t xs|s small|s done|j t xs|j t xs|j t xs|s use].
  1:{ inversion valid; subst. exact h. }
  all: destruct p; inversion valid; subst q; cbn [inv rows i pending] in *.
  - split. exact h. apply Nat.le_0_l.
  - exact (conj (proj1 h) small).
  - destruct h as [eq le]. rewrite (Nat.le_antisymm _ _ le done) in eq. exact eq.
  - exact (conj (proj1 h) (conj (proj2 h) eq_refl)).
  - destruct h as [eq [lt held]]. inversion held; subst.
    split. rewrite nextprefix. reflexivity. exact lt.
  - exact h.
  - rewrite h in use. exact (conj h use).
Qed.
Definition recorded (r:Registers) :=
  forall bit, status r=Some bit -> engine (prefix count) bit.
Lemma status_preserved : forall b e r r' s, In e (edges (code w)) ->
  recorded r -> inv b (stage w (dst e)) s -> Step b r (ins e) r' -> recorded r'.
Proof.
  intros b e r r' s mem old hold step.
  destruct (compatible _ _ mem) as [edge hit].
  remember (ins e) as op eqn:tag in step. destruct step; try exact old.
  rewrite (hit (eq_sym tag)) in edge.
  assert (post:stage w (dst e)=After).
  { destruct (stage w (src e)); simpl in edge; congruence. }
  rewrite post in hold. intros x eq. inversion eq; subst x. exact (proj2 hold).
Qed.
Theorem exact_path : forall b pc r s, Path b pc r s ->
  Reach w b pc r /\ inv b (stage w pc) s /\ recorded r.
Proof.
  intros b pc r s path. induction path as [| |e r s r' s' mem prior [reached [h seen]] step move].
  - split. constructor. split. destruct w; reflexivity. intros x no. discriminate.
  - split. apply Caught. split. destruct w; reflexivity. intros x no. discriminate.
  - pose proof (preserve _ _ _ _ _ _ move (proj1 (compatible w e mem)) h) as holds.
    split. exact (Take _ _ _ _ _ mem reached step). split. exact holds.
    exact (status_preserved _ _ _ _ _ mem seen holds step).
Qed.
Theorem every_unsat : Run A.UNSAT ->
  engine (map read (seq 0 count)) false /\ Public w (Some false) A.UNSAT.
Proof.
  intros [b [pc [r [s [z [path [terminal [eq reply]]]]]]]].
  destruct (exact_path _ _ _ _ path) as [reach [well seen]].
  pose proof (Returned _ _ _ _ _ reach terminal eq) as pub. rewrite reply in pub.
  pose proof (public_unsat _ _ pub) as bit. split.
  - exact (seen false bit).
  - rewrite bit in pub. exact pub.
Qed.
End Buffer.

Lemma readback_from : forall k m count j,
  map (P.load 64 k m) (seq j count) = P.readback 64 k m j count.
Proof.
  intros k m count. induction count as [|n ih]; intro j.
  - reflexivity.
  - simpl. rewrite ih. reflexivity.
Qed.
Theorem readback_exact : forall k m count,
  map (P.load 64 k m) (seq 0 count) = P.readback 64 k m 0 count.
Proof. intros. apply readback_from. Qed.
Print Assumptions checked.
Print Assumptions exact_path.
Print Assumptions every_unsat.
Print Assumptions readback_exact.

(* Reachability with an arbitrary count. Follow the pre-existing path
   by factoring it at the guard, and execute the loop body repeatedly. *)
Definition pre w := firstn (pre_size w) (W.route w).
Definition body w := firstn (loop_size w) (skipn (pre_size w) (W.route w)).
Definition post w := skipn (loop_size w) (skipn (pre_size w) (W.route w)).
Definition event_dec : forall p q:Event, {p=q}+{p<>q}.
Proof. decide equality. Defined.
Definition consume ev (acts:list Event) :=
  if event_dec ev Idle then Some acts else
  match acts with
  | [] => None
  | a::tail => if event_dec ev a then Some tail else None
  end.
Fixpoint walk w (route:list nat) acts pc r : option (PC * Registers) :=
  match route with
  | [] => match acts with [] => Some (pc,r) | _ => None end
  | k::ks =>
    match nth_error (edges (code w)) k with
    | None => None
    | Some e =>
      if Nat.eqb (W.number (src e)) (W.number pc) then
        match W.tick (ins e) r, consume (action w e) acts with
        | Some r',Some next => walk w ks next (dst e) r'
        | _,_ => None
        end
      else None
    end
  end.
Lemma blocks : forall w,
  walk w (pre w) [Reset] (entry (code w)) empty = Some (guard_pc w,empty) /\
  walk w (body w) [Enter;Fetch;Append;Increment] (guard_pc w) empty =
    Some (guard_pc w,empty) /\
  walk w (post w) [Leave;Invoke] (guard_pc w) empty = Some (W.exit_pc w,W.done).
Proof. intros []; repeat split; reflexivity. Qed.

Section Feasible.
Variable T:Type.
Variable w:A.Build.
Variable count:nat.
Variable read:nat -> T.
Variable engine:list T -> bool -> Prop.
Notation goes := (Move T count read engine false).
Notation reaches := (Path T w count read engine false).
Fixpoint drive (acts:list Event) (s t:State T) :=
  match acts with
  | [] => s=t
  | a::rest => exists mid, goes a s mid /\ drive rest mid t
  end.
Lemma consume_ok : forall ev acts next s t, consume ev acts=Some next ->
  drive acts s t -> exists mid, goes ev s mid /\ drive next mid t.
Proof.
  intros ev acts next s t. unfold consume. destruct (event_dec ev Idle) as [eq|diff].
  - intros hit run. inversion hit; subst. exists s. split. constructor. exact run.
  - destruct acts as [|a acts]; [discriminate|].
    destruct (event_dec ev a) as [same|miss]; [|discriminate].
    intros hit run. inversion hit; subst. exact run.
Qed.
Lemma execute_block : forall route acts pc r s t pc' r',
   walk w route acts pc r = Some (pc',r') ->
   reaches pc r s -> drive acts s t -> reaches pc' r' t.
Proof.
  intros route. induction route as [|k ks ih]; intros acts pc r s t pc' r' eq h d.
  - destruct acts; [|discriminate]. simpl in d. inversion eq; subst. exact h.
  - cbn [walk] in eq.
    destruct (nth_error (edges (code w)) k) as [e|] eqn:arc; [|discriminate].
    destruct (Nat.eqb _ _) eqn:test; [|discriminate]. apply W.same_pc in test. subst pc.
    destruct (W.tick (ins e) r) as [a|] eqn:tick; [|discriminate].
    destruct (consume (action w e) acts) as [next|] eqn:used; [|discriminate].
    destruct (consume_ok _ _ _ _ _ used d) as [u [move later]].
    refine (ih next _ _ u _ _ _ eq _ later).
    exact (Go T w count read engine false e r s a u (nth_error_In _ _ arc)
          h (W.tick_step _ _ _ tick) move).
Qed.
Definition at_test j := Mem T j None (prefix T read j).
Theorem test_reached : forall j, j<=count -> reaches (guard_pc w) empty (at_test j).
Proof.
  intros j. induction j as [|j ih]; intro le.
  - refine (execute_block _ _ _ _ (blank T) _ _ _ (proj1 (blocks w))
              (First T w count read engine false) _).
    exists (blank T). split. constructor. reflexivity.
  - pose proof (ih (Nat.le_trans _ _ _ (Nat.le_succ_diag_r j) le)) as prior.
    refine (execute_block _ _ _ _ _ _ _ _ (proj1 (proj2 (blocks w))) prior _).
    exists (at_test j). split. apply Yes. exact le.
    exists (Mem T j (Some (read j)) (prefix T read j)). split. constructor.
    exists (Mem T j None (prefix T read j++[read j])). split. constructor.
    exists (at_test (S j)). split.
    + unfold at_test. rewrite nextprefix. constructor.
    + reflexivity.
Qed.
Theorem false_reachable : engine (map read (seq 0 count)) false ->
    Run T w count read engine A.UNSAT.
Proof.
  intro call. assert (loaded : reaches (W.exit_pc w) W.done (at_test count)).
  { refine (execute_block _ _ _ _ _ _ _ _ (proj2 (proj2 (blocks w)))
             (test_reached count (Nat.le_refl _)) _).
    exists (at_test count). split. apply No. apply Nat.le_refl.
    exists (at_test count). split. apply Use. exact call. reflexivity. }
  exists false,(W.exit_pc w),W.done,(at_test count),(Nonnegative 0).
  split. exact loaded. split. destruct w; simpl; auto.
  split. reflexivity. destruct w; reflexivity.
Qed.
End Feasible.
Print Assumptions blocks.
Print Assumptions test_reached.
Print Assumptions false_reachable.


End LoaderBridge.
