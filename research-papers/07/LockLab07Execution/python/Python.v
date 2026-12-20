
(* Bytecode semantics for the normal decline slice of the public solve methods. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Import ListNotations.
Module ByteBridge.
Module A := NegativeApi.
Module F := NativeRewrite.
Module P := ProductionLink.
Module D := SourceDispatch.
Definition cap : nat := (10 * 10) * ((10 * 10) * 10).
Local Opaque cap.
Definition select (na flag:bool) (n:nat) :=
  if na then if flag then A.NativeAdapter else A.NativeFast
  else if Nat.ltb 64 n then A.Unified128 else A.Unified64.
Inductive LocalName := SelfVar | CountVar | RowsVar | TraceVar | AnswerVar | TimerVar.
Inductive Method := CheckMethod | Solve | Verify | NewUnified | NewNative | Clock.
Inductive Attr := ToChecker | ToCertified | ToOriginal | ToSolve | ToRewrite.
Inductive Op :=
  | Resume | Read (k:LocalName) | Save (k:LocalName)
  | Field (a:Attr) | WriteOriginal | Global (fn:Method)
  | Constant (n:nat) | IfPresent (skip:nat)
  | TraceKeyword | Call (argc:nat) | Drop | Return.
(* Generated prefix through the first RETURN_VALUE. Jumps skip a count
   of decoded instructions, excluding inline cache words. *)
Definition unifiedBytecode : list Op :=
  [Resume; Read SelfVar; Field ToChecker; Field ToCertified;
   Read CountVar; Read RowsVar; Call 2; Save AnswerVar;
   Read AnswerVar; IfPresent 22; Global Verify; Read CountVar;
   Read RowsVar; Constant 128; Call 3; Drop;
   Read SelfVar; Field ToOriginal; IfPresent 4; Global NewUnified;
   Call 0; Read SelfVar; WriteOriginal; Read SelfVar;
   Field ToOriginal; Field ToSolve; Read CountVar; Read RowsVar;
   Read TraceVar; TraceKeyword; Call 3; Return].
Definition nativeBytecode : list Op :=
  [Resume; Global Clock; Call 0; Save TimerVar;
   Read SelfVar; Field ToChecker; Field ToCertified; Read CountVar;
   Read RowsVar; Call 2; Save AnswerVar; Read AnswerVar;
   IfPresent 22; Global Verify; Read CountVar; Read RowsVar;
   Constant 256; Call 3; Drop; Read SelfVar;
   Field ToOriginal; IfPresent 6; Global NewNative; Read SelfVar;
   Field ToRewrite; Call 1; Read SelfVar; WriteOriginal;
   Read SelfVar; Field ToOriginal; Field ToSolve; Read CountVar;
   Read RowsVar; Call 2; Return].
Inductive Object :=
  | NullSlot | PyNone | EmptyLocal | Self | Checker | Stamp
  | Func (fn:Method) | Count (n:nat) | Input (f:F.Formula)
  | Switch (b:bool) | Instance (na rewrite:bool) | Answer (r:A.Reply).
Inductive Event :=
  | Decline (n:nat) (f:F.Formula)
  | Validate (n:nat) (f:F.Formula) (limit:nat)
  | Invoke (w:A.Build) (n:nat) (f:F.Formula) (trace:bool) (result:A.Reply).
Record Frame := frame {
  stack:list Object; saved:Object; timer:Object; cached:Object;
  keyword:bool; history:list Event }.
Definition move s xs := frame xs (saved s) (timer s) (cached s) (keyword s) (history s).
Definition after s xs es := frame xs (saved s) (timer s) (cached s) false es.
Section Machine.
Variable na:bool.
Variable n:nat.
Variable rows:F.Formula.
Variable flag:bool.
Variable response:A.Reply.
Definition local s i :=
  match i with
  | SelfVar => Self | CountVar => Count n | RowsVar => Input rows
  | TraceVar => Switch flag | AnswerVar => saved s | TimerVar => timer s
  end.
Definition read_attr s a x xs :=
  match a,x with
  | ToChecker,Self => Some (move s (Checker::xs))
  | ToCertified,Checker => Some (move s (Checker::Func CheckMethod::xs))
  | ToOriginal,Self => Some (move s (cached s::xs))
  | ToSolve,Instance b r => Some (move s (Instance b r::Func Solve::xs))
  | ToRewrite,Self => Some (move s (Switch flag::xs))
  | _,_ => None
  end.
Definition finish s b rew m f trace xs :=
  Some (after s (Answer response::xs)
       (Invoke (select b rew m) m f trace response::history s)).
(* The top of the value stack comes first. Global calls use NULL and a
   function. Unbound method calls use a receiver and a function. *)
Definition invoke s (arity:nat) :=
  match arity,keyword s,stack s with
  | 0,false,Func Clock::NullSlot::xs => Some (after s (Stamp::xs) (history s))
  | 2,false,Input f::Count m::Checker::Func CheckMethod::xs =>
       Some (after s (PyNone::xs) (Decline m f::history s))
  | 3,false,Count limit::Input f::Count m::Func Verify::NullSlot::xs =>
       Some (after s (PyNone::xs) (Validate m f limit::history s))
  | 0,false,Func NewUnified::NullSlot::xs =>
       Some (after s (Instance false false::xs) (history s))
  | 1,false,Switch r::Func NewNative::NullSlot::xs =>
       Some (after s (Instance true r::xs) (history s))
  | 3,true,Switch t::Input f::Count m::Instance false r::Func Solve::xs =>
       finish s false r m f t xs
  | 2,false,Input f::Count m::Instance true r::Func Solve::xs =>
       finish s true r m f false xs
  | _,_,_ => None
  end.
Definition step s op :=
  match op with
  | Resume => Some s
  | Read i => Some (move s (local s i::stack s))
  | Constant limit => Some (move s (Count limit::stack s))
  | Global fn => Some (move s (Func fn::NullSlot::stack s))
  | TraceKeyword => Some (frame (stack s) (saved s) (timer s) (cached s) true (history s))
  | Call k => invoke s k
  | _ =>
      match op,stack s with
      | Field a,x::xs => read_attr s a x xs
      | Save AnswerVar,x::xs => Some (frame xs x (timer s) (cached s) (keyword s) (history s))
      | Save TimerVar,x::xs => Some (frame xs (saved s) x (cached s) (keyword s) (history s))
      | WriteOriginal,Self::x::xs => Some (frame xs (saved s) (timer s) x (keyword s) (history s))
      | Drop,_::xs => Some (move s xs)
      | _,_ => None
      end
  end.
Fixpoint execute (fuel:nat) (code:list Op) (s:Frame) : option (A.Reply*list Event) :=
  match fuel,code with
  | S _,Return::_ =>
      match stack s with
      | [Answer r] => Some (r,history s)
      | _ => None
      end
  | S k, IfPresent skip::rest =>
      match stack s with
      | [] => None
      | x::xs => execute k (match x with PyNone => rest | _ => skipn skip rest end) (move s xs)
      end
  | S k,op::rest =>
      match step s op with Some t => execute k rest t | None => None end
  | _,_ => None
  end.
Definition entry (warm:bool) :=
  frame [] EmptyLocal EmptyLocal
    (if warm then Instance na (if na then flag else false) else PyNone) false [].
Definition program := if na then nativeBytecode else unifiedBytecode.
Definition result warm := execute (length program) program (entry warm).
End Machine.
Lemma unifiedStep0 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (10 + z) unifiedBytecode (entry false flag warm) =
  execute n f flag response z (skipn 10 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma unifiedStep1 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (6 + z) (skipn 10 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Decline n f]) =
  execute n f flag response z (skipn 16 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Validate n f 128;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma unifiedStep2 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (7 + z) (skipn 16 unifiedBytecode) (frame [] PyNone EmptyLocal (if warm then Instance false false else PyNone) false [Validate n f 128;Decline n f]) =
  execute n f flag response (if warm then (4 + z) else z) (skipn 23 unifiedBytecode) (frame [] PyNone EmptyLocal (Instance false false) false [Validate n f 128;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep0 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (13 + z) nativeBytecode (entry true flag warm) =
  execute n f flag response z (skipn 13 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep1 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (6 + z) (skipn 13 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Decline n f]) =
  execute n f flag response z (skipn 19 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Validate n f 256;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Lemma nativeStep2 : forall n f flag response (warm:bool) (z:nat),
  execute n f flag response (9 + z) (skipn 19 nativeBytecode) (frame [] PyNone Stamp (if warm then Instance true flag else PyNone) false [Validate n f 256;Decline n f]) =
  execute n f flag response (if warm then (6 + z) else z) (skipn 28 nativeBytecode) (frame [] PyNone Stamp (Instance true flag) false [Validate n f 256;Decline n f]).
Proof. intros n f flag response [] z; reflexivity. Qed.
Theorem compute_path : forall na n f flag response warm,
  result na n f flag response warm =
  Some (response,[Invoke (select na flag n) n f (if na then false else flag) response;
                  Validate n f (if na then 256 else 128);Decline n f]).
Proof.
  intros [] n f flag response warm.
  - refine (eq_trans (nativeStep0 n f flag response warm 22) _).
    refine (eq_trans (nativeStep1 n f flag response warm 16) _).
    refine (eq_trans (nativeStep2 n f flag response warm 7) _).
    destruct warm; reflexivity.
  - refine (eq_trans (unifiedStep0 n f flag response warm 22) _).
    refine (eq_trans (unifiedStep1 n f flag response warm 16) _).
    refine (eq_trans (unifiedStep2 n f flag response warm 9) _).
    destruct warm; reflexivity.
Qed.
Definition Engine := A.Build -> nat -> F.Formula -> bool -> A.Reply -> Prop.
Definition allowed (engine:Engine) (n:nat) (f:F.Formula) event :=
  match event with
  | Decline m g => m=n /\ g=f
  | Validate m g limit => 1<=m /\ m<=limit /\ length g<=cap
  | Invoke w m g trace r => engine w m g trace r
  end.
Definition Run (engine:Engine) w n f warm flag r :=
  select (P.native w) flag n = w /\
  exists response es,
    result (P.native w) n f flag response warm = Some (r,es) /\
    Forall (allowed engine n f) es.
Lemma route_limit : forall w, (if P.native w then 256 else 128) = D.limit_for (P.policy w).
Proof. intros []; reflexivity. Qed.
Theorem routing : forall engine w n f warm flag r, Run engine w n f warm flag r ->
  select (P.native w) flag n = w.
Proof. intros engine w n f warm flag r h. exact (proj1 h). Qed.
Theorem exact_run : forall engine w n f warm flag r, Run engine w n f warm flag r <->
  select (P.native w) flag n = w /\
  (1<=n /\ n<=D.limit_for (P.policy w) /\ length f<=cap) /\
  engine w n f (if P.native w then false else flag) r.
Proof.
  intros engine w n f warm flag r. split.
  - intros [eq [response [es [run checks]]]]. rewrite compute_path in run.
    injection run as reply trace. subst response. subst es.
    rewrite eq,route_limit in checks.
    inversion checks as [|e xs first rest]; subst.
    inversion rest as [|e xs second tail]; subst.
    exact (conj eq (conj second first)).
  - intros [eq [lim original]]. split. exact eq.
    exists r. eexists. split. apply compute_path.
    rewrite eq,route_limit. constructor. exact original. constructor. exact lim.
    constructor. split; reflexivity. constructor.
Qed.
Theorem bounds : forall engine w n f warm flag r, Run engine w n f warm flag r ->
  1<=n /\ n<=D.limit_for (P.policy w) /\ length f<=cap.
Proof. intros engine w n f warm flag r h. exact (proj1 (proj2 (proj1 (exact_run _ _ _ _ _ _ _) h))). Qed.
Theorem forwarded : forall engine w n f warm flag, Run engine w n f warm flag A.UNSAT ->
  engine w n f (if P.native w then false else flag) A.UNSAT.
Proof. intros engine w n f warm flag h. exact (proj2 (proj2 (proj1 (exact_run _ _ _ _ _ _ _) h))). Qed.
Print Assumptions compute_path.
Print Assumptions exact_run.
Print Assumptions bounds.
Print Assumptions forwarded.
End ByteBridge.
