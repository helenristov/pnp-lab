(* Root ranking inequalities. Variables are arbitrary integers with the displayed bounds. *)
Require Import Coq.ZArith.ZArith Coq.micromega.Lia.
Open Scope Z_scope.
Theorem hub_above_core (k A : Z) :
  1 <= k -> 81 <= A ->
  (A + 3584*k)*(A + 49) > (A + 301 + 392*k)*(A + 384).
Proof. intros Hk HA. nia. Qed.
Theorem core_bound_above_block (k A : Z) :
  1 <= k -> 81 <= A ->
  (A + 301 + 392*k)*(A + 384) > (A + 112)^2.
Proof. intros Hk HA. nia. Qed.
Print Assumptions hub_above_core.
Print Assumptions core_bound_above_block.
