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
be deleted. Random 4-regular 3-XOR, [P]'s family, satisfies E0–E2 with
high probability: E0 by a first-moment count, E1 by [P, Lemma 4.2] and E2
from a published spectral-gap theorem. Corollary N4 states the resulting
unconditional theorem for that family, for widths up to about
(ln *n*)/25.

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

* **E0** is proved below ("E0 for random 4-regular 3-XOR") with
  *L* = ⌊(ln *n*)/5⌋, by a first-moment count.
* **E1** is [P, Lemma 4.2], with ε = 1/5 and *r* = ⌊ε_P*n*⌋, where
  ε_P ≈ 2.5·10⁻⁵ (see "E1 for random 4-regular 3-XOR").
* **E2** is proved below ("E2 for random 4-regular 3-XOR"), from a
  published spectral-gap theorem, with *c*₂ = (7 − 2√6)/8 − *o*(1) ≈ 0.26.

So all three hold for that family. Corollary N4 below states the
resulting unconditional theorem.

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

## E1 for random 4-regular 3-XOR

[P, Lemma 4.2] states the following, for a set *S* of equations and
*U*(*S*) the variables exactly one of whose sockets is matched into *S*.
With probability at least 1 − (393/16 + *o*(1))/*n*, every *S* with
1 ≤ |*S*| ≤ ε_P*n* has |*U*(*S*)| ≥ |*S*|/5. Here ε_P = (2κ)^(−5/2) ≈ 2.4989·10⁻⁵
and κ = (4*e*/3)(*e*/1.6)^1.6·1.6³ ≈ 34.66.

When no equation repeats a variable, *U*(*S*) is exactly ∂*S*. So E1 holds
with **ε = 1/5 and *r* = ⌊ε_P*n*⌋**.

**Checking his constants.** I re-derived the key steps, but not the
lemma's other details.

* **Large sets.** The bound for *s* ≥ 3 is
  *P*_*s* ≤ [κ(*s*/*n*)^(2/5)]^*s*, using |*V*(*S*)| < 1.6*s*. Its constant is
  κ = (4*e*/3)(*e*/1.6)^1.6·1.6³, and κε_P^(2/5) = 1/2, both as stated.
* **Pairs.** The pair term has coefficient 385/16 = 24.0625, which
  matches a direct evaluation of C(*m*, 2)·C(*n*, 3)·(12)₆/(4*n*)₆.

Conditioning on no repeated variable multiplies the failure probability
by at most a constant, as in Propositions E0 and E2.

**The cost of using [P]'s constants:**

* **Width.** ε = 1/5 makes E0's range (*w* + 2)/ε ≤ *L* read
  *w* ≤ (ln *n*)/25 − 2.
* **Lemma N1.** It gives width at least *r*/10 − |π|, the same as
  [P, Lemma 4.3] when π is empty.

## Theorem N without hypotheses

> **Corollary N4.** Let *F* be [P]'s random 4-regular 3-XOR system on *n*
> variables, conditioned on no equation repeating a variable, and let
> *w* = ⌊(ln *n*)/25⌋ − 2. With probability 1 − *o*(1), *F* is unsatisfiable
> and has the following property. Every DPR⁻ refutation of *F* that never
> deletes an input clause, and whose PR clauses that are not RUP all have
> width at most *w*, has at least 2^(*cn* − *o*(*n*)) lines, with
> *c* = (ε_P/10)²/(8 ln 2) ≈ 1.13·10⁻¹², the constant of [P, Theorem 1.1].

*Proof.* Combine the pieces:

1. **[P]'s results.** By [P, Lemma 4.1 and the proof of Theorem 1.1], *F*
   is unsatisfiable and of full column rank with probability 1 − *O*(1/*n*).
   Conditioning on no repeated variable keeps this 1 − *O*(1/*n*), by [P,
   Remark 5.2].
2. **The three hypotheses.** E0, E1 and E2 hold with probability 1 − *o*(1)
   by Propositions E0 and E2 and [P, Lemma 4.2], with
   *L* = ⌊(ln *n*)/5⌋, ε = 1/5, *r* = ⌊ε_P*n*⌋ and *c*₂ = 0.26.
3. **Theorem N's side conditions.** With *w* ≤ (ln *n*)/25 − 2:
   * (*w* + 2)/ε ≤ *L*;
   * *N*_w = 4*w*·9^(*w*+3) = *n*^(0.088 + *o*(1)), which is far below *r*/30
     and *c*₂*r*/3, as Lemma N3 needs;
   * δ_w = 48*N*_w = *n*^(0.09 + *o*(1)), so *T*_w = *o*(*n*).
4. **The bound.** Lemma N1 gives
   Res_w ≥ exp((*r*/10 − *w* − 6)²/(8*n*)) = 2^(*cn* − *O*(log *n*)).
   Theorem N then gives at least 2^(*cn* − *O*(log *n*) − *T*_w − log(*n*+1))
   lines. ∎

**What this is, honestly.**

* **The proof is complete, modulo review.** Theorem N plus three
  propositions, two of which rest on published or preprint work: [BDH],
  and [P]'s Lemmas 4.1–4.2 and Remark 5.2.
* **It is asymptotic only.** *w* ≥ 1 needs ln *n* ≥ 75, about
  *n* ≥ 10³³, and [P]'s own bound is vacuous below *n* ≈ 4·10¹³. Like
  [P]'s theorem, this is a statement about the limit, not about any
  formula one could write down.
* **The width range is small.** Clauses of width up to about (ln *n*)/25
  is a genuine narrow-clause class, but a modest one. A better boundary
  constant than 1/5 (E1) or a larger *L* (E0) would widen it.

## E0 for random 4-regular 3-XOR

[P]'s random system is a configuration model. It has *n* variables with
4 sockets each and *m* = 4*n*/3 equations with 3 slots each, and a
uniformly random perfect matching pairs the 4*n* slots with the 4*n*
sockets.

> **Proposition E0.** Let *L* = ⌊(ln *n*)/5⌋. With probability
> 1 − *O*(*n*^(−1/5) log *n*), every set *J* of at most *L* equations has
> |*V*(*J*)| ≥ 2|*J*|. In particular E0 holds. The same is true conditioned
> on no equation repeating a variable.

*Proof.* If some set *J* of *t* ≤ *L* equations has |*V*(*J*)| ≤ 2*t* − 1,
there is a set *V* of exactly *v* = 2*t* − 1 variables containing
*V*(*J*), for *n* large. Then all 3*t* slots of *J* are matched to sockets
of *V*.

1. **Counting candidates.** There are at most (*em*/*t*)^*t* choices of
   *J*, at most (*en*/*v*)^*v* choices of *V*, and at most (4*v*)^(3*t*)
   injective maps from *J*'s slots to *V*'s sockets.
2. **The chance of one candidate.** A given set of 3*t* slot–socket pairs
   all occurs in the matching with probability at most (4*n* − 3*t*)^(−3*t*).
3. **The expected number.** Multiplying, the expected number of such
   candidates is at most

   (4*e*/3)^*t* · *e*^*v* · *t*^(−*t*) · *v*^(3*t*−*v*) · *n*^(*v*−2*t*) · (1 − 3*t*/(4*n*))^(−3*t*).

   With *v* = 2*t* − 1, the power of *n* is *n*^(−1). Also
   *v*^(3*t*−*v*) ≤ (2*t*)^(*t*+1) and *e*^*v* ≤ *e*^(2*t*). So the
   expectation is at most 2*t*·*C*^*t*/*n*·(1 + *o*(1)), where
   *C* = 8*e*³/3 ≈ 53.56.
4. **Summing over sizes.** Over 1 ≤ *t* ≤ *L*, the total is at most
   2*L*·*C*^*L*·(1 + *o*(1))/*n*. Since *C*^*L* ≤ *n*^((ln *C*)/5) = *n*^0.796,
   the total is *O*(*n*^(−0.204) log *n*), and Markov's inequality gives the
   claim.
5. **Conditioning.** Conditioning on an event of probability bounded away
   from 0, such as no equation repeating a variable [P, Remark 5.2],
   multiplies the failure probability by at most a constant. ∎

The count needs *J* neither connected nor of any particular shape, so
Proposition E0 is slightly stronger than E0: every set of at most *L*
equations, connected or not, has at least twice as many variables as
equations. Any *L* = *c* ln *n* with *c* < 1/ln *C* ≈ 0.251 works the same
way. The bound converges slowly. For example, at *n* = 10⁹ (*L* = 4) the
failure bound is about 0.07, and at *n* = 10¹³ (*L* = 5) about 0.0004.

**What *L* allows.** Theorem N uses E0 for sets of at most (*w* + 2)/ε
equations. With *L* = ⌊(ln *n*)/5⌋ this allows widths up to about
ε(ln *n*)/5 − 2, which is of order log *n* for constant ε. With [P]'s
very small ε, it is vacuous at any size one could run, as are the
theorem's other constants.

## E2 for random 4-regular 3-XOR

**The spectral theorem used.** Brito, Dumitriu and Harris [BDH,
Theorem 4(i)] treat the uniform random simple bipartite graph with *n*
vertices of degree *d*₁ on one side and *m* of degree *d*₂ ≤ *d*₁ on the
other, with *d*₁ and *d*₂ fixed. Its adjacency matrix has second
eigenvalue at most √(*d*₁ − 1) + √(*d*₂ − 1) + *o*(1), asymptotically almost
surely. Equivalently, that bounds the second singular value of the
biadjacency matrix. Their proof works in the configuration model and
conditions on the outcome being simple.

**The match with [P]'s family.** [P]'s random system is the configuration
model with variables of degree 4 and equations of degree 3, so *d*₁ = 4
and *d*₂ = 3. Its factor graph is simple exactly when no equation repeats
a variable, and [P, Remark 5.2] shows this happens with probability
bounded away from 0, without spoiling [P, Theorem 1.1]. Conditioned on
it, the factor graph is uniform among simple (4,3)-biregular graphs, so
[BDH] applies. (Their Theorem 4(iii) also gives full column rank with
high probability, which [P] proves separately.)

> **Proposition E2.** Let the factor graph of an *m*-equation system be a
> simple (4,3)-biregular graph whose biadjacency matrix has second
> singular value σ₂. Then every set *A* of at most *m*/2 equations has at
> least (12 − σ₂²)|*A*|/8 variables occurring both in *A* and outside it.
> With σ₂ ≤ √3 + √2 + *o*(1), this gives E2 with
> *c*₂ = (7 − 2√6)/8 − *o*(1) ≈ 0.2626, for every *A* with |*A*| ≤ *m*/2.

*Proof.* Let *M* be the *m* × *n* incidence matrix (equations by
variables), with row sums 3 and column sums 4.

1. **The equation graph.** *A*_eq = *MM*ᵀ − 3*I* is symmetric with
   non-negative entries and every row sum 3·4 − 3 = 9. Its entry for two
   equations is the number of variables they share. Its eigenvalues are
   σᵢ² − 3, so the second largest is λ₂ = σ₂² − 3.
2. **Edges leaving *A*.** For a weighted graph with constant row sum *d*,
   the standard spectral bound gives
   *e*(*A*, Ā) ≥ (*d* − λ₂)|*A*||Ā|/*m* ≥ (*d* − λ₂)|*A*|/2 when
   |*A*| ≤ *m*/2. Here *d* − λ₂ = 12 − σ₂².
3. **From edges to shared variables.** A variable with *k* occurrences in
   *A* and 4 − *k* outside contributes *k*(4 − *k*) ≤ 4 to *e*(*A*, Ā). Only
   shared variables contribute, so there are at least *e*(*A*, Ā)/4 of
   them, which is (12 − σ₂²)|*A*|/8.

With σ₂² ≤ (√3 + √2)² + *o*(1) = 5 + 2√6 + *o*(1), this is
(7 − 2√6 − *o*(1))|*A*|/8. ∎

So E2 holds asymptotically almost surely for [P]'s family conditioned on
its factor graph being simple, and so for some instance at every large
size that also satisfies [P, Theorem 1.1]. [BDH] gives no explicit rate,
so "asymptotically almost surely" here means probability 1 − *o*(1). E2
is needed only for |*A*| > *r*, but the proposition gives it for all
|*A*| ≤ *m*/2.

**Reference.** [BDH] G. Brito, I. Dumitriu and K. D. Harris, *Spectral
gap in random bipartite biregular graphs and applications*,
[arXiv:1804.07808](https://arxiv.org/abs/1804.07808) (v5). It is
published in *Combinatorics, Probability and Computing* (2022); the
volume and pages still need checking.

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

The estimates settle near 2 + 2√6 ≈ 6.899, the value Proposition E2
predicts from [BDH], so the implied *c*₂ is close to 0.2626. Power iteration
approaches λ₂ from below, so these estimates sit slightly under the
limit, as expected. The samples include equations with repeated
variables, which the proposition excludes; they make no visible
difference here.

## What remains

1. **E0–E2 are done** (Propositions E0 and E2, and [P, Lemma 4.2]), and
   Corollary N4 states the unconditional result. What remains there is
   review, and better constants to widen the width range.
2. **An independent check of the bootstrap.** It is the new step, and it
   is short. A proof-complexity reader should look at it first.
3. **Constants.** With [P]'s expansion constants the bound is vacuous at
   any size one could run. It is an asymptotic statement only.
4. **Limits that remain:** wide PR clauses (width beyond *c*₀ log *n*),
   deletion of input clauses, and formulas that are not of full rank,
   such as Tseitin, where the result is false as stated.
