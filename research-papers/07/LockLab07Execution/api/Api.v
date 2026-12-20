
(* Finite-derivation simulation for the pre-optimization locklab wrappers.
   Each normal arc has a status-level operation. A compiler dump supplies
   the graph; Coq checks the proposed history invariant against every arc. *)
Require Import Coq.Lists.List Coq.Bool.Bool Coq.Arith.PeanoNat.
Module ReturnLink.
Import ListNotations.
Module A := NegativeApi.
Inductive Integer := Minus (predecessor:nat) | Nonnegative (value:nat).
Definition classify z :=
  match z with Nonnegative 0 => A.CZero | Nonnegative 1 => A.COne | _ => A.CError end.
Inductive Op := Silent | Call | Branch (b:bool) | Write (v:nat) | Error | Copy.
Definition emit op : A.Trace :=
  match op with
  | Silent => [] | Call => [A.Invoke] | Branch b => [A.Check b]
  | Write v => [A.SetTemp (classify (Nonnegative v))]
  | Error => [A.SetError] | Copy => [A.Move]
  end.
Record Registers := Reg { status : option bool; temporary : option Integer;
                            result : option Integer }.
Definition empty := Reg None None None.
(* A branch with an unrelated condition has two possible silent edges.
   A branch that tests sat is constrained by the previous solve call. *)
Inductive Step (b:bool) : Registers -> Op -> Registers -> Prop :=
| Stutter : forall r, Step b r Silent r
| Solve : forall v tmp rc, Step b (Reg v tmp rc) Call (Reg (Some b) tmp rc)
| Test : forall v tmp rc, Step b (Reg (Some v) tmp rc) (Branch v) (Reg (Some v) tmp rc)
| Save : forall v tmp rc n, Step b (Reg v tmp rc) (Write n) (Reg v (Some (Nonnegative n)) rc)
| SetMinusOne : forall v tmp rc, Step b (Reg v tmp rc) Error (Reg v tmp (Some (Minus 0)))
| Assign : forall v tmp rc, Step b (Reg v tmp rc) Copy (Reg v tmp tmp).
Definition resume (b:bool) (r:Registers) (suffix:A.Trace) :=
  A.exec suffix b (status r) (option_map classify (temporary r)) (option_map classify (result r)).
Lemma step_simulates : forall b pre op post, Step b pre op post ->
  forall suffix, resume b pre (emit op ++ suffix) = resume b post suffix.
Proof.
  intros b pre op post H suffix. destruct H; try reflexivity.
  destruct v; reflexivity.
Qed.

Inductive PC :=
  L0 | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 |
  L10 | L11 | L12 | L13 | L14 | L15 | L16 | L17 | L18 | L19 |
  L20 | L21 | L22 | L23 | L24 | L25 | L26 | L27 | L28 | L29 |
  L30 | L31 | L32 | L33 | L34 | L35 | L36 | L37 | L38 | L39 |
  L40 | L41 | L42 | L43 | L44 | L45 | L46 | L47 | L48 | L49 |
  L50 | L51 | L52 | L53 | L54 | L55 | L56 | L57 | L58 | L59 |
  L60 | L61 | L62 | L63 | L64 | L65 | L66 | L67 | L68 | L69 |
  L70 | L71 | L72 | L73 | L74 | L75 | L76 | L77 | L78 | L79 |
  L80 | L81 | L82 | L83 | L84 | L85 | L86 | L87 | L88 | L89 |
  L90 | L91 | L92 | L93 | L94 | L95 | L96 | L97 | L98 | L99 |
  L100 | L101 | L102 | L103 | L104 | L105 | L106 | L107 | L108 | L109 |
  L110 | L111 | L112 | L113 | L114 | L115 | L116 | L117 | L118 | L119 |
  L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 | L129 |
  L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 |
  L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 |
  L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 |
  L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 |
  L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 |
  L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 |
  L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 | L198 | L199 |
  L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 | L208 | L209 |
  L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 |
  L220 | L221 | L222 | L223 | L224 | L225 | L226 | L227 | L228 | L229 |
  L230 | L231 | L232 | L233 | L234 | L235 | L236 | L237 | L238 | L239 |
  L240 | L241 | L242 | L243 | L244 | L245 | L246 | L247 | L248 | L249 |
  L250 | L251 | L252 | L253 | L254 | L255 | L256 | L257 | L258 | L259.
Record Arc := Edge { src:PC; ins:Op; dst:PC }.
Record Graph := Program { entry:PC; handler:PC; edges:list Arc; returns:list PC }.
Definition Certificate := PC -> list A.Trace.
Record Decoder := Decode { allowed:list nat; if_true:A.Reply; if_false:A.Reply }.
Definition graphU := Program L0 L196
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L22; Edge L13 Silent L14; Edge L14 Silent L15;
   Edge L15 Silent L16; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L22; Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22;
   Edge L21 Silent L25; Edge L22 Silent L23; Edge L23 Error L24; Edge L25 Silent L26;
   Edge L26 Silent L27; Edge L27 Silent L28; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L88; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L51; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L71;
   Edge L61 Silent L62; Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65;
   Edge L65 Silent L71; Edge L65 Silent L66; Edge L66 Silent L67; Edge L67 Silent L68;
   Edge L67 Silent L74; Edge L68 Silent L69; Edge L69 Silent L70; Edge L70 Silent L71;
   Edge L70 Silent L74; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L76;
   Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77; Edge L77 Silent L78;
   Edge L78 Silent L79; Edge L78 Silent L82; Edge L79 Silent L80; Edge L80 Error L81;
   Edge L82 Silent L83; Edge L83 Silent L84; Edge L84 Silent L85; Edge L85 Silent L86;
   Edge L86 Silent L87; Edge L87 Silent L88; Edge L88 Silent L89; Edge L89 Silent L45;
   Edge L89 Silent L90; Edge L90 Silent L91; Edge L91 Silent L92; Edge L92 Call L93;
   Edge L93 (Branch true) L94; Edge L93 (Branch false) L106; Edge L94 Silent L95; Edge L95 Silent L96;
   Edge L96 Silent L97; Edge L97 Silent L103; Edge L97 Silent L98; Edge L98 Silent L99;
   Edge L99 Silent L100; Edge L100 Silent L101; Edge L101 Silent L102; Edge L102 Silent L103;
   Edge L102 Silent L106; Edge L103 Silent L104; Edge L104 Silent L105; Edge L105 Silent L108;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L110;
   Edge L110 Silent L111; Edge L110 Silent L114; Edge L111 Silent L112; Edge L112 Error L113;
   Edge L114 Silent L115; Edge L115 Silent L116; Edge L116 Silent L117; Edge L117 Silent L118;
   Edge L118 Silent L119; Edge L119 Silent L120; Edge L120 Silent L121; Edge L121 Silent L122;
   Edge L122 Silent L123; Edge L123 Silent L124; Edge L123 Silent L170; Edge L124 Silent L125;
   Edge L125 Silent L126; Edge L126 Silent L127; Edge L127 Silent L128; Edge L128 Silent L129;
   Edge L129 Silent L130; Edge L130 Silent L131; Edge L131 Silent L132; Edge L132 Silent L133;
   Edge L133 Silent L134; Edge L134 Silent L135; Edge L135 Silent L136; Edge L136 Silent L137;
   Edge L137 Silent L138; Edge L138 Silent L139; Edge L139 Silent L140; Edge L140 Silent L141;
   Edge L141 Silent L142; Edge L142 Silent L143; Edge L143 Silent L144; Edge L144 Silent L145;
   Edge L145 Silent L146; Edge L146 Silent L147; Edge L147 Silent L148; Edge L148 Silent L149;
   Edge L149 Silent L150; Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L156; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L161 Silent L162; Edge L162 Silent L163; Edge L163 Silent L164; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L171; Edge L170 Silent L171; Edge L171 Silent L172; Edge L172 Silent L173;
   Edge L173 (Branch true) L174; Edge L173 (Branch false) L177; Edge L174 Silent L175; Edge L175 (Write 1) L176;
   Edge L176 Silent L179; Edge L177 Silent L178; Edge L178 (Write 0) L179; Edge L179 Silent L180;
   Edge L180 Copy L181; Edge L182 Silent L183; Edge L183 Silent L184; Edge L184 Silent L185;
   Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188; Edge L188 Silent L189;
   Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192; Edge L192 Silent L193;
   Edge L193 Silent L194; Edge L194 Silent L195; Edge L195 Silent L196; Edge L196 Silent L197;
   Edge L197 Silent L198; Edge L198 Silent L199; Edge L199 Silent L200; Edge L200 Silent L201;
   Edge L201 Silent L202; Edge L202 Error L203; Edge L204 Silent L205; Edge L205 Silent L206;
   Edge L206 Silent L207; Edge L207 Silent L208; Edge L208 Silent L209; Edge L209 Silent L210;
   Edge L210 Silent L211]
  [L24; L81; L113; L181; L203].
Definition bagU0 : list A.Trace := [[]].
Definition bagU1 : list A.Trace := [[A.SetError]].
Definition bagU2 : list A.Trace := [[A.Invoke]].
Definition bagU3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagU4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagU5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagU6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagU7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagU8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagU9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagU10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagU11 : list A.Trace := [].
Definition certU : Certificate := fun i => match i with
 | L24 | L81 | L203 => bagU1
 | L93 => bagU2
 | L94 | L95 | L96 | L97 | L98 | L99 | L100 | L101 | L102 | L103 | L104 | L105 => bagU3
 | L106 | L107 | L108 | L109 | L110 | L111 | L112 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 => bagU4
 | L113 => bagU5
 | L174 | L175 => bagU6
 | L176 => bagU7
 | L177 | L178 => bagU8
 | L179 | L180 => bagU9
 | L181 => bagU10
 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L204 | L205 | L206 | L207 | L208 | L209 | L210 | L211 | L212 => bagU11
 | _ => bagU0 end.
Definition graphW := Program L0 L220
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L22; Edge L13 Silent L14; Edge L14 Silent L15;
   Edge L15 Silent L16; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L22; Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22;
   Edge L21 Silent L25; Edge L22 Silent L23; Edge L23 Error L24; Edge L25 Silent L26;
   Edge L26 Silent L27; Edge L27 Silent L28; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L108; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L51; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L62;
   Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65; Edge L65 Silent L66;
   Edge L66 Silent L67; Edge L67 Silent L68; Edge L68 Silent L69; Edge L69 Silent L70;
   Edge L70 Silent L71; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L74;
   Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77; Edge L77 Silent L78;
   Edge L78 Silent L79; Edge L79 Silent L80; Edge L80 Silent L81; Edge L81 Silent L91;
   Edge L81 Silent L82; Edge L82 Silent L83; Edge L83 Silent L84; Edge L84 Silent L85;
   Edge L85 Silent L91; Edge L85 Silent L86; Edge L86 Silent L87; Edge L87 Silent L88;
   Edge L87 Silent L94; Edge L88 Silent L89; Edge L89 Silent L90; Edge L90 Silent L91;
   Edge L90 Silent L94; Edge L91 Silent L92; Edge L92 Silent L93; Edge L93 Silent L96;
   Edge L94 Silent L95; Edge L95 Silent L96; Edge L96 Silent L97; Edge L97 Silent L98;
   Edge L98 Silent L99; Edge L98 Silent L102; Edge L99 Silent L100; Edge L100 Error L101;
   Edge L102 Silent L103; Edge L103 Silent L104; Edge L104 Silent L105; Edge L105 Silent L106;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L45;
   Edge L109 Silent L110; Edge L110 Silent L111; Edge L111 Silent L112; Edge L112 Call L113;
   Edge L113 (Branch true) L114; Edge L113 (Branch false) L126; Edge L114 Silent L115; Edge L115 Silent L116;
   Edge L116 Silent L117; Edge L117 Silent L123; Edge L117 Silent L118; Edge L118 Silent L119;
   Edge L119 Silent L120; Edge L120 Silent L121; Edge L121 Silent L122; Edge L122 Silent L123;
   Edge L122 Silent L126; Edge L123 Silent L124; Edge L124 Silent L125; Edge L125 Silent L128;
   Edge L126 Silent L127; Edge L127 Silent L128; Edge L128 Silent L129; Edge L129 Silent L130;
   Edge L130 Silent L131; Edge L130 Silent L134; Edge L131 Silent L132; Edge L132 Error L133;
   Edge L134 Silent L135; Edge L135 Silent L136; Edge L136 Silent L137; Edge L137 Silent L138;
   Edge L138 Silent L139; Edge L139 Silent L140; Edge L140 Silent L141; Edge L141 Silent L142;
   Edge L142 Silent L143; Edge L143 Silent L144; Edge L144 Silent L145; Edge L145 Silent L146;
   Edge L146 Silent L147; Edge L147 Silent L148; Edge L147 Silent L194; Edge L148 Silent L149;
   Edge L149 Silent L150; Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L156; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L161 Silent L162; Edge L162 Silent L163; Edge L163 Silent L164; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L170; Edge L170 Silent L171; Edge L171 Silent L172; Edge L172 Silent L173;
   Edge L173 Silent L174; Edge L174 Silent L175; Edge L175 Silent L176; Edge L176 Silent L177;
   Edge L177 Silent L178; Edge L178 Silent L179; Edge L179 Silent L180; Edge L180 Silent L181;
   Edge L181 Silent L182; Edge L182 Silent L183; Edge L183 Silent L184; Edge L184 Silent L185;
   Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188; Edge L188 Silent L189;
   Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192; Edge L192 Silent L193;
   Edge L193 Silent L195; Edge L194 Silent L195; Edge L195 Silent L196; Edge L196 Silent L197;
   Edge L197 (Branch true) L198; Edge L197 (Branch false) L201; Edge L198 Silent L199; Edge L199 (Write 1) L200;
   Edge L200 Silent L203; Edge L201 Silent L202; Edge L202 (Write 0) L203; Edge L203 Silent L204;
   Edge L204 Copy L205; Edge L206 Silent L207; Edge L207 Silent L208; Edge L208 Silent L209;
   Edge L209 Silent L210; Edge L210 Silent L211; Edge L211 Silent L212; Edge L212 Silent L213;
   Edge L213 Silent L214; Edge L214 Silent L215; Edge L215 Silent L216; Edge L216 Silent L217;
   Edge L217 Silent L218; Edge L218 Silent L219; Edge L219 Silent L220; Edge L220 Silent L221;
   Edge L221 Silent L222; Edge L222 Silent L223; Edge L223 Silent L224; Edge L224 Silent L225;
   Edge L225 Silent L226; Edge L226 Error L227; Edge L228 Silent L229; Edge L229 Silent L230;
   Edge L230 Silent L231; Edge L231 Silent L232; Edge L232 Silent L233; Edge L233 Silent L234;
   Edge L234 Silent L235]
  [L24; L101; L133; L205; L227].
Definition bagW0 : list A.Trace := [[]].
Definition bagW1 : list A.Trace := [[A.SetError]].
Definition bagW2 : list A.Trace := [[A.Invoke]].
Definition bagW3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagW4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagW5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagW6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagW7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagW8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagW9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagW10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagW11 : list A.Trace := [].
Definition certW : Certificate := fun i => match i with
 | L24 | L101 | L227 => bagW1
 | L113 => bagW2
 | L114 | L115 | L116 | L117 | L118 | L119 | L120 | L121 | L122 | L123 | L124 | L125 => bagW3
 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L163 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 => bagW4
 | L133 => bagW5
 | L198 | L199 => bagW6
 | L200 => bagW7
 | L201 | L202 => bagW8
 | L203 | L204 => bagW9
 | L205 => bagW10
 | L206 | L207 | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 | L228 | L229 | L230 | L231 | L232 | L233 | L234 | L235 | L236 => bagW11
 | _ => bagW0 end.
Definition graphN := Program L0 L243
  [Edge L0 Silent L1; Edge L1 Silent L2; Edge L2 Silent L3; Edge L3 Silent L4;
   Edge L4 Silent L5; Edge L5 Silent L6; Edge L6 Silent L7; Edge L7 Silent L8;
   Edge L8 Silent L9; Edge L9 Silent L10; Edge L10 Silent L11; Edge L11 Silent L12;
   Edge L12 Silent L13; Edge L13 Silent L14; Edge L14 Silent L15; Edge L15 Silent L16;
   Edge L16 Silent L25; Edge L16 Silent L17; Edge L17 Silent L18; Edge L18 Silent L19;
   Edge L19 Silent L20; Edge L20 Silent L21; Edge L21 Silent L22; Edge L22 Silent L25;
   Edge L22 Silent L23; Edge L23 Silent L24; Edge L24 Silent L25; Edge L24 Silent L28;
   Edge L25 Silent L26; Edge L26 Error L27; Edge L28 Silent L29; Edge L29 Silent L30;
   Edge L30 Silent L31; Edge L31 Silent L32; Edge L32 Silent L33; Edge L33 Silent L34;
   Edge L34 Silent L35; Edge L35 Silent L36; Edge L36 Silent L37; Edge L37 Silent L38;
   Edge L38 Silent L39; Edge L39 Silent L40; Edge L40 Silent L41; Edge L41 Silent L42;
   Edge L42 Silent L43; Edge L43 Silent L44; Edge L44 Silent L45; Edge L45 Silent L46;
   Edge L46 Silent L47; Edge L47 Silent L48; Edge L48 Silent L49; Edge L49 Silent L50;
   Edge L50 Silent L118; Edge L51 Silent L52; Edge L52 Silent L53; Edge L53 Silent L54;
   Edge L54 Silent L55; Edge L55 Silent L56; Edge L56 Silent L57; Edge L57 Silent L58;
   Edge L58 Silent L59; Edge L59 Silent L60; Edge L60 Silent L61; Edge L61 Silent L62;
   Edge L62 Silent L63; Edge L63 Silent L64; Edge L64 Silent L65; Edge L65 Silent L66;
   Edge L66 Silent L67; Edge L67 Silent L68; Edge L68 Silent L69; Edge L69 Silent L70;
   Edge L70 Silent L71; Edge L71 Silent L72; Edge L72 Silent L73; Edge L73 Silent L85;
   Edge L73 Silent L74; Edge L74 Silent L75; Edge L75 Silent L76; Edge L76 Silent L77;
   Edge L77 Silent L78; Edge L78 Silent L85; Edge L78 Silent L79; Edge L79 Silent L80;
   Edge L80 Silent L81; Edge L81 Silent L82; Edge L81 Silent L88; Edge L82 Silent L83;
   Edge L83 Silent L84; Edge L84 Silent L85; Edge L84 Silent L88; Edge L85 Silent L86;
   Edge L86 Silent L87; Edge L87 Silent L90; Edge L88 Silent L89; Edge L89 Silent L90;
   Edge L90 Silent L91; Edge L91 Silent L92; Edge L92 Silent L93; Edge L93 Silent L94;
   Edge L94 Silent L95; Edge L95 Silent L96; Edge L96 Silent L97; Edge L97 Silent L98;
   Edge L98 Silent L99; Edge L99 Silent L100; Edge L100 Silent L101; Edge L101 Silent L102;
   Edge L102 Silent L103; Edge L102 Silent L106; Edge L103 Silent L104; Edge L104 Error L105;
   Edge L106 Silent L107; Edge L107 Silent L108; Edge L108 Silent L109; Edge L109 Silent L110;
   Edge L110 Silent L111; Edge L111 Silent L112; Edge L112 Silent L113; Edge L113 Silent L114;
   Edge L114 Silent L115; Edge L115 Silent L116; Edge L116 Silent L117; Edge L117 Silent L118;
   Edge L118 Silent L119; Edge L119 Silent L51; Edge L119 Silent L120; Edge L120 Silent L121;
   Edge L121 Silent L122; Edge L122 Silent L123; Edge L123 Call L124; Edge L124 Silent L125;
   Edge L125 Silent L126; Edge L126 Silent L127; Edge L126 Silent L130; Edge L127 Silent L128;
   Edge L128 Silent L129; Edge L129 Silent L132; Edge L130 Silent L131; Edge L131 Silent L132;
   Edge L132 Silent L133; Edge L133 Silent L134; Edge L134 Silent L135; Edge L135 Silent L136;
   Edge L136 Silent L137; Edge L137 Silent L138; Edge L138 Silent L139; Edge L139 Silent L140;
   Edge L140 Silent L141; Edge L141 Silent L142; Edge L142 Silent L143; Edge L143 Silent L144;
   Edge L144 (Branch true) L145; Edge L144 (Branch false) L156; Edge L145 Silent L146; Edge L146 Silent L147;
   Edge L147 Silent L148; Edge L148 Silent L153; Edge L148 Silent L149; Edge L149 Silent L150;
   Edge L150 Silent L151; Edge L151 Silent L152; Edge L152 Silent L153; Edge L152 Silent L156;
   Edge L153 Silent L154; Edge L154 Silent L155; Edge L155 Silent L158; Edge L156 Silent L157;
   Edge L157 Silent L158; Edge L158 Silent L159; Edge L159 Silent L160; Edge L160 Silent L161;
   Edge L160 Silent L164; Edge L161 Silent L162; Edge L162 Error L163; Edge L164 Silent L165;
   Edge L165 Silent L166; Edge L166 Silent L167; Edge L167 Silent L168; Edge L168 Silent L169;
   Edge L169 Silent L170; Edge L170 Silent L171; Edge L170 Silent L217; Edge L171 Silent L172;
   Edge L172 Silent L173; Edge L173 Silent L174; Edge L174 Silent L175; Edge L175 Silent L176;
   Edge L176 Silent L177; Edge L177 Silent L178; Edge L178 Silent L179; Edge L179 Silent L180;
   Edge L180 Silent L181; Edge L181 Silent L182; Edge L182 Silent L183; Edge L183 Silent L184;
   Edge L184 Silent L185; Edge L185 Silent L186; Edge L186 Silent L187; Edge L187 Silent L188;
   Edge L188 Silent L189; Edge L189 Silent L190; Edge L190 Silent L191; Edge L191 Silent L192;
   Edge L192 Silent L193; Edge L193 Silent L194; Edge L194 Silent L195; Edge L195 Silent L196;
   Edge L196 Silent L197; Edge L197 Silent L198; Edge L198 Silent L199; Edge L199 Silent L200;
   Edge L200 Silent L201; Edge L201 Silent L202; Edge L202 Silent L203; Edge L203 Silent L204;
   Edge L204 Silent L205; Edge L205 Silent L206; Edge L206 Silent L207; Edge L207 Silent L208;
   Edge L208 Silent L209; Edge L209 Silent L210; Edge L210 Silent L211; Edge L211 Silent L212;
   Edge L212 Silent L213; Edge L213 Silent L214; Edge L214 Silent L215; Edge L215 Silent L216;
   Edge L216 Silent L218; Edge L217 Silent L218; Edge L218 Silent L219; Edge L219 Silent L220;
   Edge L220 (Branch true) L221; Edge L220 (Branch false) L224; Edge L221 Silent L222; Edge L222 (Write 1) L223;
   Edge L223 Silent L226; Edge L224 Silent L225; Edge L225 (Write 0) L226; Edge L226 Silent L227;
   Edge L227 Copy L228; Edge L229 Silent L230; Edge L230 Silent L231; Edge L231 Silent L232;
   Edge L232 Silent L233; Edge L233 Silent L234; Edge L234 Silent L235; Edge L235 Silent L236;
   Edge L236 Silent L237; Edge L237 Silent L238; Edge L238 Silent L239; Edge L239 Silent L240;
   Edge L240 Silent L241; Edge L241 Silent L242; Edge L242 Silent L243; Edge L243 Silent L244;
   Edge L244 Silent L245; Edge L245 Silent L246; Edge L246 Silent L247; Edge L247 Silent L248;
   Edge L248 Silent L249; Edge L249 Error L250; Edge L251 Silent L252; Edge L252 Silent L253;
   Edge L253 Silent L254; Edge L254 Silent L255; Edge L255 Silent L256; Edge L256 Silent L257;
   Edge L257 Silent L258]
  [L27; L105; L163; L228; L250].
Definition bagN0 : list A.Trace := [[]].
Definition bagN1 : list A.Trace := [[A.SetError]].
Definition bagN2 : list A.Trace := [[A.Invoke]].
Definition bagN3 : list A.Trace := [[A.Invoke; A.Check true]].
Definition bagN4 : list A.Trace := [[A.Invoke; A.Check false]; [A.Invoke; A.Check true]].
Definition bagN5 : list A.Trace := [[A.Invoke; A.Check false; A.SetError]; [A.Invoke; A.Check true; A.SetError]].
Definition bagN6 : list A.Trace := [[A.Invoke; A.Check false; A.Check true]; [A.Invoke; A.Check true; A.Check true]].
Definition bagN7 : list A.Trace := [[A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagN8 : list A.Trace := [[A.Invoke; A.Check false; A.Check false]; [A.Invoke; A.Check true; A.Check false]].
Definition bagN9 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne]].
Definition bagN10 : list A.Trace := [[A.Invoke; A.Check false; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check false; A.Check true; A.SetTemp A.COne; A.Move]; [A.Invoke; A.Check true; A.Check false; A.SetTemp A.CZero; A.Move]; [A.Invoke; A.Check true; A.Check true; A.SetTemp A.COne; A.Move]].
Definition bagN11 : list A.Trace := [].
Definition certN : Certificate := fun i => match i with
 | L27 | L105 | L250 => bagN1
 | L124 | L125 | L126 | L127 | L128 | L129 | L130 | L131 | L132 | L133 | L134 | L135 | L136 | L137 | L138 | L139 | L140 | L141 | L142 | L143 | L144 => bagN2
 | L145 | L146 | L147 | L148 | L149 | L150 | L151 | L152 | L153 | L154 | L155 => bagN3
 | L156 | L157 | L158 | L159 | L160 | L161 | L162 | L164 | L165 | L166 | L167 | L168 | L169 | L170 | L171 | L172 | L173 | L174 | L175 | L176 | L177 | L178 | L179 | L180 | L181 | L182 | L183 | L184 | L185 | L186 | L187 | L188 | L189 | L190 | L191 | L192 | L193 | L194 | L195 | L196 | L197 | L198 | L199 | L200 | L201 | L202 | L203 | L204 | L205 | L206 | L207 | L208 | L209 | L210 | L211 | L212 | L213 | L214 | L215 | L216 | L217 | L218 | L219 | L220 => bagN4
 | L163 => bagN5
 | L221 | L222 => bagN6
 | L223 => bagN7
 | L224 | L225 => bagN8
 | L226 | L227 => bagN9
 | L228 => bagN10
 | L229 | L230 | L231 | L232 | L233 | L234 | L235 | L236 | L237 | L238 | L239 | L240 | L241 | L242 | L251 | L252 | L253 | L254 | L255 | L256 | L257 | L258 | L259 => bagN11
 | _ => bagN0 end.
Definition code (w:A.Build) := match w with
  | A.Unified64 => graphU | A.Unified128 => graphW
  | A.NativeFast | A.NativeAdapter => graphN end.
Definition certificate (w:A.Build) := match w with
  | A.Unified64 => certU | A.Unified128 => certW
  | A.NativeFast | A.NativeAdapter => certN end.
Definition decoder (w:A.Build) := match w with
  | A.Unified64 => Decode [0; 1] A.SAT A.UNSAT
  | A.Unified128 => Decode [0; 1] A.SAT A.UNSAT
  | A.NativeFast => Decode [0; 1] A.SAT A.UNSAT
  | A.NativeAdapter => Decode [0; 1] A.SAT A.UNSAT
  end.

(* The two forms represent all integer results, including errors outside
   the wrapper's three ordinary values. Minus k denotes -(k+1). *)
Definition python (w:A.Build) (z:Integer) :=
  let d:=decoder w in
  match z with
  | Minus _ => A.Raised
  | Nonnegative n =>
    if existsb (Nat.eqb n) (allowed d) then
       if Nat.eqb n 0 then if_false d else if_true d
    else A.Raised
  end.
Lemma python_agrees : forall w z, python w z = A.decode w (classify z).
Proof. intros w z. destruct w; destruct z as [n|[|[|n]]]; reflexivity. Qed.

Definition same_event (x y:A.Event) : {x=y}+{x<>y}.
Proof. decide equality; decide equality. Defined.
Definition member (p:A.Trace) (ps:list A.Trace) :=
  if in_dec (list_eq_dec same_event) p ps then true else false.
Lemma member_in : forall p ps, member p ps = true -> In p ps.
Proof. intros p ps. unfold member. destruct (in_dec _ _ _); auto. discriminate. Qed.
Definition at_pc (w:A.Build) (i:PC) := certificate w i.
Definition edge_closed w (e:Arc) :=
  forallb (fun p => member (p ++ emit (ins e)) (at_pc w (dst e))) (at_pc w (src e)).
Definition final_closed w i :=
  forallb (fun p => member (p ++ [A.Finish]) (A.paths w)) (at_pc w i).
Definition verified w :=
  let g:=code w in
     member [] (at_pc w (entry g)) &&
    (member [] (at_pc w (handler g)) &&
    (forallb (edge_closed w) (edges g) && forallb (final_closed w) (returns g))).
Theorem certificate_checked : forall w, verified w = true.
Proof. intros []; reflexivity. Qed.

(* Explicit small steps with no depth or history bound. The catch-only
   entry starts with no status because it overwrites the result with -1. *)
Inductive Reach (w:A.Build) (b:bool) : PC -> Registers -> Prop :=
| Begin : Reach w b (entry (code w)) empty
| Caught : Reach w b (handler (code w)) empty
| Take : forall e before after, In e (edges (code w)) ->
    Reach w b (src e) before -> Step b before (ins e) after ->
    Reach w b (dst e) after.
Theorem any_prefix : forall w b i r, Reach w b i r ->
  exists p, In p (at_pc w i) /\
    forall rest, A.run (p++rest) b = resume b r rest.
Proof.
  intros w b i r path. pose proof (certificate_checked w) as checked.
  unfold verified in checked. repeat rewrite andb_true_iff in checked.
  destruct checked as [start [catch [arcs exits]]].
  induction path as [| |e before after present path ih delta].
  - exists []. split. exact (member_in _ _ start). intro rest. reflexivity.
  - exists []. split. exact (member_in _ _ catch). intro rest. reflexivity.
  - destruct ih as [p [allowedHere agrees]].
    pose proof (proj1 (forallb_forall _ _) arcs e present) as valid.
    unfold edge_closed in valid.
    exists (p++emit (ins e)). split.
    + exact (member_in _ _ (proj1 (forallb_forall _ _) valid p allowedHere)).
    + intro rest. rewrite <- app_assoc, agrees. exact (step_simulates _ _ _ _ delta rest).
Qed.
Inductive Public (w:A.Build) : option bool -> A.Reply -> Prop :=
| Returned : forall b i r z, Reach w b i r ->
    In i (returns (code w)) -> result r = Some z ->
    Public w (status r) (python w z).
Theorem public_trace : forall w seen answer, Public w seen answer ->
  exists t b z, In t (A.paths w) /\ A.run t b = Some (seen,z) /\ A.decode w z = answer.
Proof.
  intros w seen answer hr. destruct hr as [b i r z path final eq].
  destruct (any_prefix _ _ _ _ path) as [p [history agrees]].
  pose proof (certificate_checked w) as checked.
  unfold verified in checked. repeat rewrite andb_true_iff in checked.
  destruct checked as [_ [_ [_ exits]]].
  pose proof (proj1 (forallb_forall _ _) exits i final) as ok.
  unfold final_closed in ok.
  exists (p++[A.Finish]),b,(classify z). split.
  - exact (member_in _ _ (proj1 (forallb_forall _ _) ok p history)).
  - split.
    + rewrite agrees. unfold resume. rewrite eq. reflexivity.
    + symmetry. exact (python_agrees w z).
Qed.
Theorem public_unsat : forall w seen, Public w seen A.UNSAT -> seen = Some false.
Proof.
  intros w seen p. destruct (public_trace _ _ _ p) as [t [b [z [i [run ans]]]]].
  exact (proj2 (A.unsat_origin _ _ _ _ _ i run ans)).
Qed.
Print Assumptions step_simulates.
Print Assumptions python_agrees.
Print Assumptions certificate_checked.
Print Assumptions any_prefix.
Print Assumptions public_trace.
Print Assumptions public_unsat.
End ReturnLink.
