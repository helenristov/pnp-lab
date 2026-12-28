# Narrow PR clauses in whole refutations: localization at every step

*Draft, 28 December 2026. Not independently reviewed. It continues
[`pr-simulation.md`](pr-simulation.md) (Lemma S1, Theorem S2, Corollaries
S3–S5) and cites Podgorski's preprint [P] (Zenodo record 24883939, v1.0,
not peer reviewed) for the explicit size–width inequality [P, Lemma 2.3]
and the basic facts on unit propagation [P, Lemma 2.1].*

## Result

Corollary S5 of [`pr-simulation.md`](pr-simulation.md) needed a condition
on the *witnesses*: each must be near-empty or near-total. This note
replaces that condition with one on the *clauses*: every PR clause that is
not RUP must be narrow.

> **Theorem N.** Let *F* be an unsatisfiable 3-XOR system of full column
> rank satisfying the expansion hypotheses E0–E2 below. Every DPR⁻
> refutation of *F* that never deletes an input clause, and in which
> every PR clause that is not RUP has width at most *w*, has at least
>
> (Res_w − |*F*| − *n* − *w* − 2) / (2^(*T*_w)·(*n* + 1))
>
> lines. Here Res_w ≥ exp((ε*r*/2 − *w* − 6)²/(8*n*)) and
> *T*_w = max(3*w*, δ_w + 2), with δ_w = 2^(*O*(*w*)) given in Lemma N3.
> With *r* linear in *n*, this is 2^(Ω(*n*)) for *w* ≤ *c*₀ log *n*.

RUP clauses may have any width, and clauses other than input clauses may
be deleted. Whether random 4-regular 3-XOR, [P]'s family, satisfies
E0–E2 with high probability is the main thing left to check (see
"Hypotheses").

The new idea is a **bootstrap**. Localizing a witness needs unit
propagation through the current clause set to be *sound*: it must not
refute small, locally consistent assignments. For the first step that is
a property of *F*. For later steps the derived clauses could break it.
But Theorem S2's simulation derives every clause so far by resolution,
cheaply as long as the steps so far were cheap. A propagation conflict
would then give a cheap resolution refutation of *F* ∧ π, which the
lower bound for *F* ∧ π rules out. So the simulation stays cheap as long
as it has been cheap, step by step.

## Setting and hypotheses

*F* has *n* variables and *m* equations, each on three variables and
written as its four clauses. Two equations are **adjacent** if they share
a variable. For a set *J* of equations:

* *V*(*J*) is the set of variables occurring in *J*;
* ∂*J* is the set of variables occurring in exactly one equation of *J*;
* Σ*J* is the sum of *J*'s equations, an equation whose support is the
  set of variables occurring an odd number of times, so ∂*J* ⊆ supp Σ*J*.

**Hypotheses.**

* **E0 (locally sparse).** Every connected set *J* of at most *L*
  equations has |*V*(*J*)| ≥ 2|*J*|, so it contains at most one cycle.
  Then |∂*J*| ≥ 2|*V*(*J*)| − 3|*J*| ≥ |*J*|.
* **E1 (boundary expansion).** Every set *J* of at most *r* equations has
  |∂*J*| ≥ ε|*J*|.
* **E2 (no two large pieces).** Every set *A* of equations with
  *r* < |*A*| ≤ *m*/2 has at least *c*₂|*A*| variables occurring both in
  *A* and outside it.

**Status of the hypotheses for random 4-regular 3-XOR:**

* **E0** with *L* = *c* log *n* follows from the usual first-moment count:
  sets with |*V*| ≤ 2|*J*| − 1 are expected *O*(*C*^|*J*|/*n*) times.
* **E1** with *r* linear in *n* and some constant ε > 0 is the kind of
  expansion [P] uses for its size–width argument. I have not checked that
  its constants match.
* **E2** would follow from a spectral gap of the equation graph, by
  Cheeger's inequality.
  [`expansion_check.py`](expansion_check.py) estimates the gap on samples
  (see "Numerical check").

None of the three is proved here for that family.

**Local consistency.** A partial assignment π is **locally inconsistent**
if some *K* ⊆ *F* with |*K*| ≤ *r* has supp Σ*K* ⊆ dom π and π violates
Σ*K*; otherwise it is **locally consistent**. A clause *C* is **locally
implied** if α = ¬*C* is locally inconsistent.

## Lemmas

**Lemma N1 (the lower bound for *F* ∧ π).** If π is locally consistent,
then every resolution refutation of *F* ∧ π (π as unit clauses) has width
at least ε*r*/2 − |π| and at least
exp((ε*r*/2 − |π| − 4)²/(8*n*)) lines.

*Proof.* For a clause *E*, let μ(*E*) be the least |*J*| with *J* ⊆ *F* and
*J* ∧ π ⊨ *E*.

* **Axioms are cheap.** μ is at most 1 on axioms, and
  μ(*E*) ≤ μ(*E*₁) + μ(*E*₂) for a resolvent.
* **μ(⊥) > *r*.** If *J* ∧ π is unsatisfiable, linear algebra gives
  *K* ⊆ *J* with supp Σ*K* ⊆ dom π and Σ*K* violated by π. So
  |*J*| ≤ *r* would make π locally inconsistent.
* **A mid-size clause is wide.** Some clause *E* of the refutation has
  *r*/2 < μ(*E*) ≤ *r*; take a minimal *J*. A variable *x* of ∂*J* outside
  vars(*E*) ∪ dom π lies in only one equation *e* of *J*. By minimality
  some assignment satisfies *J* ∖ {*e*} and π but falsifies *E*. Flipping
  *x* if needed then satisfies *J* ∧ π while still falsifying *E*, a
  contradiction. So ∂*J* ⊆ vars(*E*) ∪ dom π, and E1 gives
  |*E*| ≥ ε*r*/2 − |π|.
* **Size.** The size bound is [P, Lemma 2.3] with initial width 3. ∎

**Lemma N2 (locally implied clauses are cheap).** If *C* has width *w*
and is locally implied, with *w*/ε ≤ *L*, then for any witness τ the pair
(*C*, τ) has a closing tree with at most 2^(3*w*) leaves.

*Proof.* Take *K* with |*K*| ≤ *r*, supp Σ*K* ⊆ vars(*C*) and α violating
Σ*K*.

* ***K* is small.** ∂*K* ⊆ vars(*C*), so E1 gives |*K*| ≤ *w*/ε ≤ *L*.
  Each connected component of *K* has boundary at least its size, by E0,
  so |*K*| ≤ *w* and |*V*(*K*)| ≤ 3*w*.
* **The tree.** Query *V*(*K*) ∖ vars(*C*). At each leaf, α ∪ β assigns
  every variable of *K* and violates Σ*K*, so it violates some equation of
  *K*, which closes the leaf by rule (1). ∎

The tree never uses τ, so Lemma N2 holds for any added clause.

**Lemma N3 (localization under sound propagation).** Let Γ ⊇ *F* and let
*C* of width *w* be PR for Γ with witness τ, with α = ¬*C* locally
consistent. Suppose unit propagation through Γ refutes no locally
consistent assignment of at most *w* + 2 literals, and
(*w* + 2)/ε ≤ *L*. Then:

1. **Full equations.** τ satisfies every equation it assigns fully.
2. **Bad equations are near *C*.** Call an equation **bad** if τ touches
   one of its clauses without satisfying it; every partly assigned
   equation is bad. Every bad equation lies within distance *w* + 2 of an
   equation containing a variable of *C*, in the equation graph. So the
   set *R* of bad equations has |*R*| ≤ *N*_w := 4*w*·9^(*w*+3).
3. **Dichotomy.** Suppose 6|*R*|/ε ≤ *r* and 3|*R*| < *c*₂*r*. Then τ either has
   discrepancy at most δ_w or leaves at most δ_w variables unassigned,
   where δ_w := 3*N*_w(1 + 3/ε).

*Proof.*

1. **Full equations.** If τ falsified an input clause, ⊥ would lie in Γ|τ,
   and PR would make propagation from α conflict. That contradicts
   soundness, since α is locally consistent and |α| = *w*.
2. **Bad equations.** Let *D* be a clause of a bad equation *e*, touched
   but not satisfied by τ. If *D*|τ were empty, case 1 applies. Otherwise
   PR says propagation from π = α ∪ ¬(*D*|τ), at most *w* + 2 literals,
   conflicts. By soundness π is locally inconsistent, witnessed by some
   *K*.
   * **A connected witness.** Components of *K* have disjoint variables,
     so π violates the sum of one component, *K**. Its boundary has at
     most *w* + 2 variables, so |*K**| ≤ *L* by E1 and |*K**| ≤ *w* + 2 by
     E0.
   * **It reaches *e*.** supp Σ*K** is not inside vars(*C*), since α is
     locally consistent, so it contains a variable of *D*|τ, which lies in
     *e*.
   * **It reaches *C*.** Suppose instead supp Σ*K** ⊆ vars(*D*|τ), at most
     two variables of *e*. Then |∂*K**| ≤ 2 and E0 force |*K**| = 2, a
     pair sharing two variables. Adding *e* gives a connected set of three
     equations on at most five variables, against E0. So supp Σ*K** also
     meets vars(*C*).
   * **Distance.** *K** is connected with at most *w* + 2 equations, so *e*
     is within distance *w* + 2 of an equation on a variable of *C*.
     Equations meeting vars(*C*) number at most 4*w*, and the equation
     graph is 9-regular, which gives the bound on |*R*|.
3. **Dichotomy.** Outside *R*, an equation is untouched or fully assigned.
   * **Components are uniform.** Two adjacent equations outside *R* are
     both untouched or both full: a full equation touches its neighbours,
     and a touched equation outside *R* is full. So each connected
     component of *F* ∖ *R* is entirely untouched or entirely full.
   * **No middle-sized components.** A union *A* of components with
     |*A*| ≤ *r* has ∂*A* ⊆ *V*(*R*), because a variable occurring once in *A*
     has its other occurrences in *R*. So |*A*| ≤ 3|*R*|/ε by E1. Every
     component therefore has at most 3|*R*|/ε equations or more than *r*.
     Adding small components one at a time shows that together they have
     at most 3|*R*|/ε equations.
   * **At most one large component.** If there were two, the smaller, *A*,
     would have *r* < |*A*| ≤ *m*/2. All variables it shares with the rest of
     *F* lie in *V*(*R*), at most 3|*R*| < *c*₂*r* of them, against E2.
     There is at least one, because |*R*| is far below *m*.
   * **Conclusion.** If τ leaves the large component untouched, dom τ
     lies within the variables of *R* and of the small components, at most
     δ_w of them. If τ assigns it fully, the unassigned variables lie
     there. ∎

## Proof of Theorem N

Run the simulation of Theorem S2 along Π. Keep a set Γ* of clauses
derived from *F* by resolution, such that every clause of the current Γᵢ
contains a clause of Γ*. Let *R*ᵢ = |Γ*| after step *i*, and let
Res_w = min over locally consistent π with |π| ≤ *w* + 2 of Res(*F* ∧ π),
which Lemma N1 bounds below.

**Soundness while the simulation is cheap.** Suppose
*R*ᵢ + *n* + *w* + 2 < Res_w, and unit propagation through Γᵢ refutes a
locally consistent π with |π| ≤ *w* + 2. Then:

1. Γ* refutes π by unit propagation [P, Lemma 2.1(b)].
2. Resolution derives a subclause of ¬π from Γ* in at most *n* lines [P,
   Lemma 2.1(c)].
3. Resolving with π's units gives a refutation of *F* ∧ π with at most
   *R*ᵢ + *n* + *w* + 2 < Res_w lines.

That contradicts Lemma N1, so Γᵢ is sound in the sense of Lemma N3.

**Each step is then cheap.** Let step *i* + 1 add *C*.

* **RUP clause:** at most *n* lines.
* **Locally implied PR clause:** Lemma N2 gives a closing tree of at most
  2^(3*w*) leaves.
* **Otherwise:** Lemma N3 applies.
  * If τ has discrepancy at most δ_w, Corollary S4 (full rank) gives a
    closing tree of at most 2^(δ_w+2) leaves.
  * If τ leaves at most δ_w variables unassigned, Corollary S3 gives one of
    at most 2^(δ_w) leaves.

In each case Lemma S1 adds at most 2^(*T*_w)(*n* + 1) lines.

**Counting.** Let *i*₀ be the first step with
*R*_(*i*₀) + *n* + *w* + 2 ≥ Res_w, if there is one. Every step before it is
cheap, so *i*₀·2^(*T*_w)(*n* + 1) ≥ Res_w − |*F*| − *n* − *w* − 2. If there is
no such step, the final ⊥ is RUP, and Γ* refutes *F*, so
|Γ*| + *n* ≥ Res(*F*) ≥ Res_w. Either way the bound follows, since π = ∅ is
allowed and so Res_w ≤ Res(*F*). ∎

**Why Tseitin escapes.** Tseitin formulas are not of full rank, so
Corollary S4 fails for them. That is exactly where Buss and Thapen's short
SPR⁻ refutations live: their cycle flips are narrow, with discrepancy 0,
and no single equation detects them.

## Numerical check of E2

[`expansion_check.py`](expansion_check.py) estimates the second eigenvalue
of the equation graph (9-regular) on random 4-regular 3-XOR samples. By
Cheeger's inequality, E2 then holds with *c*₂ ≥ (9 − λ₂)/8. The power
iteration gives estimates, not certificates. Output is in
[`expansion-check.txt`](expansion-check.txt).

| *n* | *m* | λ₂ estimates (3 samples) | Implied *c*₂ ≥ |
|---:|---:|---|---:|
| 300 | 400 | 6.716, 6.720, 6.863 | 0.267 |
| 1,200 | 1,600 | 6.873, 6.830, 6.865 | 0.266 |
| 4,800 | 6,400 | 6.869, 6.882, 6.879 | 0.265 |

The estimates settle near the value expected for a random (3,4)-biregular
structure. The incidence matrix's second singular value squared is about
(√2 + √3)² ≈ 9.90, so λ₂ ≈ 6.90 and *c*₂ ≈ 0.26. Power iteration
approaches λ₂ from below, so the implied *c*₂ values are slight
overestimates. On these samples E2 looks safe with *c*₂ ≈ 0.25. That is
evidence, not a proof.

## What remains

1. **Prove E0–E2 with high probability** for [P]'s family, with explicit
   constants. E0 and E2 are standard kinds of statement but need doing.
   E1 should be matched to [P, Section 4].
2. **An independent check of the bootstrap.** It is the new step, and it
   is short. A proof-complexity reader should look at it first.
3. **Constants.** With [P]'s expansion constants the bound is vacuous at
   any size one could run. It is an asymptotic statement only.
4. **Limits that remain:** wide PR clauses (width beyond *c*₀ log *n*),
   deletion of input clauses, and formulas that are not of full rank,
   such as Tseitin, where the result is false as stated.
