# Narrow PR clauses on Tseitin formulas: the autarky argument

*Draft, 28 December 2026. Not independently reviewed. Companion to
[`one-step-bound.md`](one-step-bound.md), whose Lemma 2 (a PR witness
must be an autarky where propagation is silent) is adapted here.*

## Why Tseitin

[`one-step-bound.md`](one-step-bound.md) ("Why condition (N) fails at
constant width") shows that on Paper 04's random family, narrow
blocked clauses are RAT and SPR but not RUP, so condition (N) of
Podgorski's width criterion fails at constant width there. On Tseitin
formulas that construction gives RUP clauses, because parity propagates.
Podgorski's preprint proves (N) for SPR on cubic graphs of large girth
and leaves PR open, where a witness may assign variables outside the
clause. This note applies the autarky argument to that case. It proves
the width-1 case outright, proves that witnesses for wider clauses are
local in a precise sense, and reports a brute-force check on small
graphs.

## Setting

*G* is a connected simple cubic graph with girth *g*, with a charge
γ(*v*) ∈ {0, 1} at each vertex and odd total charge. *T*(*G*) has a
variable per edge and, at each vertex *v* with edges *e*₁, *e*₂, *e*₃, the
four clauses forbidding the assignments of the wrong parity. It is
unsatisfiable. For a clause *C* of width *w*, *E*_*C* is its set of edges
and α = ¬*C*. For a set *S* of vertices, δ(*S*) is the set of edges with
exactly one endpoint in *S*, and γ(*S*) = Σ_{*v*∈*S*} γ(*v*).

**Lemma T0 (propagation).** Let β assign a set *E*_β of edges with
|*E*_β| ≤ *g* + 1. Unit propagation on *T*(*G*) ∧ β reaches a conflict
exactly when there is a set *S* of at most |*E*_β| − 2 vertices with
*G*[*S*] a tree, δ(*S*) ⊆ *E*_β and γ(*S*) ≠ β(δ(*S*)) (mod 2).

*Proof.* If such an *S* exists, peel it: a leaf of the tree has two
boundary edges assigned, so propagation sets its tree edge, and so on
until the last vertex has all three edges set with the wrong parity.
Conversely, take the vertices used in deriving the conflict: each
propagating vertex sets one edge, and the conflicting vertex sets none.
These vertices are connected through the edges set by propagation, which
form a spanning tree of them. A cubic tree on *s* vertices has *s* + 2
boundary edges, all of which must come from β, so *s* ≤ |*E*_β| − 2 < *g*,
and *G*[*S*] has no further edge (it would close a cycle shorter than
*g*). Summing the parity constraints over *S* counts each tree edge
twice, so the conflict means γ(*S*) ≠ β(δ(*S*)). ∎

## The witness is local

Let ω be a PR witness for a clause *C* that is not RUP, with *w* < *g*.
At a vertex *v*, let *k* be the number of its edges that ω assigns, and
call *v* **full** if *k* = 3 and **partial** if *k* = 1 or 2. For a
partial vertex, its free edges *F*ᵥ are its edges that ω leaves
unassigned, and a **wrong completion** π is an assignment to *F*ᵥ which,
together with ω, gives *v* the wrong parity. Each wrong completion is
the unique falsifying assignment of one clause *D* of *v* that ω touches
without satisfying, and *D*|ω is the clause ruling out π on *F*ᵥ.

**Lemma T1 (full vertices are correct).** ω gives every full vertex the
correct parity.

*Proof.* Otherwise ω falsifies a clause outright, and PR then requires
unit propagation from α alone to conflict, so *C* would be RUP. ∎

**Lemma T2 (partial vertices sit next to the clause).** Let *v* be
partial. For each wrong completion π, either some free edge *f* ∈ *F*ᵥ
lies in *E*_*C* with α(*f*) ≠ π(*f*), or there is a **certificate**: a set
*S* of at most *w* vertices, inducing a tree, with δ(*S*) ⊆ *E*_*C* ∪ *F*ᵥ
and γ(*S*) ≠ (α ∪ π)(δ(*S*)), whose boundary contains a free edge of *v*
outside *E*_*C*. In either case *v* is within distance *w* of an endpoint
of an edge of *C*.

*Proof.* PR requires *D*|ω to be RUP from *T*(*G*)|α. If α already
satisfies *D*|ω, which happens exactly when the first case holds, there
is nothing more. Otherwise propagation from α ∪ π conflicts, and Lemma T0
gives *S* with |*S*| ≤ (*w* + 2) − 2 = *w*. If its boundary lay inside
*E*_*C*, on which π agrees with α, propagation from α alone would
conflict and *C* would be RUP. So δ(*S*) contains a free edge of *v*
outside *E*_*C*, and *S* contains *v* or the other end of that edge. Since
|δ(*S*)| = |*S*| + 2 ≥ 3 and at most two boundary edges are free edges of
*v*, δ(*S*) also contains an edge of *C*, with an endpoint in *S*. ∎

**Lemma T3 (dichotomy).** Let *R* be the set of vertices within
distance *w* of an endpoint of an edge of *C*. Every vertex outside *R*
has 0 or 3 of its edges assigned by ω. So for each connected component
*K* of *G* − *R*, ω either assigns no edge at *K* or assigns every edge at
every vertex of *K*, with correct parities throughout.

*Proof.* The first sentence is Lemma T2. If ω assigns an edge at some
vertex of *K*, that vertex is full, its neighbours in *K* are then
touched and so full, and so on through *K*. Parities are Lemma T1. ∎

This is the parity counterpart of Lemma 7 and Proposition 10 in
[`one-step-bound.md`](one-step-bound.md): away from the clause the
witness is all or nothing. On an expander, *G* − *R* has one giant
component when *R* is small, so a witness either stays within *R* and
the small components, or assigns almost every edge.

## Width 1: no unit clause is PR

> **Theorem T4.** On a connected simple cubic graph, no unit clause is
> PR with respect to the Tseitin formula.

*Proof.* Let *C* = (ℓ) on edge *e*, with witness ω; ω assigns *e* and
falsifies α there. No unit is RUP (Lemma T0 needs at least three
assigned edges), so the lemmas apply with *w* = 1. Take a partial vertex
*v* and a wrong completion π. The excuse in Lemma T2 needs a free edge
in *E*_*C* = {*e*}, but ω assigns *e*. A certificate is a single vertex *s*
whose three edges lie in {*e*} ∪ *F*ᵥ. If *s* ≠ *v*, then *s* is joined to *v*
by both free edges, a double edge, which a simple graph does not have.
So *s* = *v*, its free edges are its two edges other than *e*, and *e* is
its one assigned edge. But π is wrong for *v* together with ω(*e*), and α
flips *e*, so *v* has the correct parity under α ∪ π: no conflict.
Hence there are no partial vertices. Every vertex has 0 or 3 edges in
dom(ω), and since *G* is connected and *e* is assigned, ω assigns every
edge with correct parity everywhere. That is a model of an
unsatisfiable formula. ∎

This is the Tseitin counterpart of Theorem 3. It may well be known; I
have not found it stated. The step that does the work, "a wrong
completion becomes correct once α flips the clause's edge", is where
parity plays the role that uniqueness plays in Lemma 3.

## Small graphs, by brute force

[`tseitin_pr_brute.py`](tseitin_pr_brute.py) tries every partial
assignment as a witness for every clause up to width 3, with charge 1
on one vertex (output in [`tseitin-pr-brute.txt`](tseitin-pr-brute.txt)):

| Graph (girth) | Width | Clauses | RUP | PR, not RUP | SPR, not RUP | Fewest witness variables outside the clause |
|---|---:|---:|---:|---:|---:|---:|
| *K*₄ (3) | 1 | 12 | 0 | 0 | 0 | – |
| *K*₄ (3) | 2 | 60 | 0 | 60 | 60 | 0 |
| *K*₄ (3) | 3 | 160 | 144 | 16 | 16 | 0 |
| *K*₃,₃ (4) | 1 | 18 | 0 | 0 | 0 | – |
| *K*₃,₃ (4) | 2 | 144 | 0 | 0 | 0 | – |
| *K*₃,₃ (4) | 3 | 672 | 24 | 624 | 624 | 0 |
| prism (3) | 1 | 18 | 0 | 0 | 0 | – |
| prism (3) | 2 | 144 | 0 | 96 | 0 | 3 |

* Width 1 agrees with Theorem T4.
* On the prism at width 2, 96 clauses are PR but not RUP and **none is
  SPR**; their witnesses assign 3 edges outside the clause. This is a
  concrete instance of what Podgorski's preprint leaves open: PR can
  make narrow non-RUP clauses where SPR cannot. Here the width is
  *g* − 1, so it does not contradict a bound for *w* well below *g*.
* On *K*₄ and *K*₃,₃, narrow SPR clauses that are not RUP exist even
  below the girth. These graphs are so small that the whole graph lies
  within distance *w* of the clause, so they say nothing about large
  girth, where Podgorski's argument applies. Graphs with girth well
  above the width are out of reach of brute force.

## What remains for wider clauses

To prove (N) for PR at width *w* well below *g* on large-girth expanders,
the certificates of Lemma T2 have to be combined into a conflict from α
alone. One case shows how. Suppose ω leaves a single edge *f* = *ab*
free. Then *a* and *b* are partial, and their wrong completions are
opposite values of *f* (otherwise some value of *f* would complete a
model). If their certificates *S*_*a* and *S*_*b* lie on opposite sides of
*f* and are disjoint, then *S* = *S*_*a* ∪ *S*_*b* induces a tree with *f*
inside it, δ(*S*) ⊆ *E*_*C*, and adding the two parity mismatches gives
γ(*S*) ≠ α(δ(*S*)): propagation from α conflicts and *C* is RUP. The
prism examples show that when the certificates overlap, as they can in
small graphs, the combination can fail.

The general argument would follow Lemma T3's two cases:

1. **Witness inside the clause's neighbourhood.** When *R* induces a
   forest (girth large relative to *w*), dom(ω) lies in a tree-like
   region, and summing parities over the full vertices should force a
   chain of certificates that combine as above.
2. **Near-total witness.** The giant component of *G* − *R* is fully
   assigned with correct parities. Summing over all full vertices
   against the odd total charge leaves an odd defect inside *R*, which
   the certificates must account for.

Neither is written out. If both go through for *w* < *cg*, then with
Podgorski's (U) and (W) this would extend his width lower bound from
SPR⁻ to PR⁻ refutations that keep the input clauses, his open case.
## The companion preprint, read

Podgorski's companion preprint (Zenodo record 24883939, v1.0,
8 December 2026, not peer reviewed; parts checked in Lean) does not
conflict with Buss and Thapen. Its exponential SPR⁻ size bound is for
**random 3-XOR systems in which every variable occurs exactly four
times**, not for Tseitin formulas (its Theorem 1.1: with probability
1 − *O*(1/*n*), every SPR⁻ refutation, and every DSPR⁻ refutation that
keeps the input clauses, has 2^(*cn*) − *O*(log *n*) lines, with
*c* ≈ 1.13·10⁻¹², vacuous below *n* ≈ 4.3·10¹³). Its method, "flip
detection", needs every witness's flip set to be detected by one
equation, which holds for full-rank systems and fails for Tseitin,
whose cycle space supplies flips that preserve every equation. For
Tseitin formulas it gives only that RAT⁻ refutations, and keep-*F*
DSPR⁻ refutations whose non-RUP SPR clauses all have width below the
girth, are exponentially long (its Corollary 6.3). Buss and Thapen's
short refutations use SPR clauses of width at least the girth, so they
escape it. My earlier summary of this as "a superpolynomial SPR⁻ bound
for Tseitin" was wrong.

Two of its points bear on this work:

* **PR with small discrepancy is covered.** By Buss and Thapen's
  simulation of discrepancy *d* at cost 2^*d*, a PR⁻ refutation of those
  3-XOR systems whose witnesses all have discrepancy at most δ needs
  2^(*cn* − δ − *O*(log *n*)) lines (its Corollary 5.1(c)). What is left
  open for PR⁻ is exactly witnesses of **large discrepancy**, which is
  the quantity Theorems 1–2 of [`one-step-bound.md`](one-step-bound.md)
  bound from below and Proposition 10 constrains.
* **Flip detection is close to Lemma T2.** Both say a witness's
  departure from α must be visible to propagation through original
  clauses near it. Flip detection handles assignment flips on the
  clause's variables; Lemmas T2–T3 also handle witnesses that assign
  variables outside the clause. [`pr-simulation.md`](pr-simulation.md)
  extends its Theorem 3.2 to PR witnesses that are near-total or of
  small discrepancy, the two ends of Lemma T3's dichotomy.
