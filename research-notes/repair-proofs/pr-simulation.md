# Simulating PR steps by resolution: extending Podgorski's flip detection

*Draft, 28 December 2026. Not independently reviewed. Builds on
Theorem 3.2 of N. Podgorski, "Exponential lower bounds for subset
propagation redundancy without new variables" (Zenodo record 24883939,
v1.0, not peer reviewed), cited below as [P].*

## Summary

Theorem 3.2 of [P] turns each SPR step of a refutation that keeps the
input clauses into a short resolution derivation, provided some input
clauses "detect" the witness's flips. Its proof uses the SPR restriction
(the witness assigns only the clause's variables) in exactly one place.
Replacing "flip the changed variables" by "overwrite with the witness"
removes that restriction. The result is a simulation of PR steps whose
cost depends on a decision tree, not on the discrepancy. Two cases
follow:

* **Near-total witnesses, on any unsatisfiable formula.** A PR step
  whose witness leaves *u* variables unassigned costs at most
  2^*u*(*n* + 1) resolution lines (Corollary S3).
* **Small discrepancy, on full-rank linear systems.** A PR step of
  discrepancy *d* on a system with equations of width at most *a* costs
  at most 2^(*d*+*a*−1)(*n* + 1) lines (Corollary S4). This recovers [P,
  Corollary 5.1(c)] directly, without first converting PR to SPR.

So on [P]'s random 4-regular 3-XOR family, keep-*F* DPR⁻ refutations need
2^(*cn* − δ − *O*(log *n*)) lines whenever every witness has discrepancy at
most δ **or** leaves at most δ variables unassigned (Corollary S5). What
stays open is the middle: witnesses with both large discrepancy and many
unassigned variables.

## The one place the proof uses dom τ = vars(*C*)

Notation is as in [P]: Γ ⊇ *F* is the current clause set, *C* is the
added clause, α = ¬*C*, τ is the witness, and the PR condition is
Γ|α ⊢₁ Γ|τ. For a set *W* ⊆ *F*, let *X* = vars(*W*) ∖ vars(*C*). The proof of
Theorem 3.2 shows Γ ⊢₁ *C* ∨ ¬β for every assignment β to *X*, where ¬β
is the clause falsified exactly by β. When σ = α ∪ β satisfies *W*,
detection gives a clause *D* ∈ *W* falsified by σ with the flip set *L*
flipped. Because dom τ = vars(*C*), that flipped assignment agrees with τ
on vars(*C*), so *D*|τ lies on *X* and is falsified by β. PR then gives
Γ|α ⊢₁ *D*|τ, hence Γ ⊢₁ *C* ∨ ¬β.

What the argument really needs is a clause *D* of *F* that is falsified
once σ is **overwritten by τ**. For SPR witnesses, overwriting and
flipping *L* coincide. For PR witnesses they do not, and overwriting is
the version that makes the argument go through.

[P, Remark 3.4(3)] asks whether the size bound survives for PR under
detection of the **changed set**: the flipped variables together with
the ones τ sets outside the clause. Its example shows that hypothesis
does not make a PR step sound relative to *F*. Overwrite detection fails
on that example, as it must, because τ satisfies every clause of *F*
there. [`pr_simulation_check.py`](pr_simulation_check.py) checks this.
Changed-set detection is the wrong generalization; overwrite detection is
the right one.

## The simulation

**Definition (closing tree).** Let *C* be PR for Γ ⊇ *F* with witness τ,
and α = ¬*C*. A **closing tree** for (*C*, τ) is a decision tree that
queries variables outside vars(*C*), in which every leaf, with path
assignment β, is closed in one of two ways:

1. α ∪ β falsifies a clause of *F*; or
2. τ ∪ β′ falsifies a clause of *F*, where β′ is β restricted to the
   variables outside dom τ.

The tree may choose which variable to query next adaptively.

**Lemma S1.** Suppose Γ ⊇ *F* and every clause of Γ contains a clause of
a set Γ* derived from *F* by resolution. If *C* is PR for Γ with witness
τ and (*C*, τ) has a closing tree with *s* leaves, then resolution
derives from Γ* a subclause of *C* in at most *s*(*n* + 1) lines.

*Proof.* Take a leaf with path β.

* **Closed by (1).** The falsified clause *D* lies inside *C* ∨ ¬β, and
  *D* ∈ *F* ⊆ Γ*.
* **Closed by (2).** *D* ∈ *F* is falsified by τ ∪ β′. Every literal of *D*
  on dom τ is false under τ, so τ does not satisfy *D*, and *D*|τ consists
  of the literals of *D* on dom β′, all falsified by β.
  * If *D*|τ is empty, then ⊥ ∈ Γ|τ, so PR gives Γ|α ⊢₁ ⊥ and Γ ⊢₁ *C*.
  * Otherwise PR gives Γ|α ⊢₁ *D*|τ, hence Γ ⊢₁ *C* ∨ *D*|τ, which is
    contained in *C* ∨ ¬β.

  In either case Γ* ⊢₁ *C* ∨ ¬β, by [P, Lemma 2.1(b)], and [P,
  Lemma 2.1(c)] gives a subclause of *C* ∨ ¬β in at most *n* lines.

Then resolve up the tree, as in the proof of [P, Theorem 3.2]: at most
*s* − 1 further lines, ending in a subclause of *C*. ∎

**Theorem S2.** Let *F* be a CNF with *n* variables and Π a DPR⁻
refutation of *F* that never deletes a clause of *F*, with *S* addition
steps. If every non-RUP PR step of Π has a witness with a closing tree
of at most *s* leaves, then Res(*F*) ≤ |*F*| + *S*·*s*(*n* + 1).

*Proof.* Induct along Π exactly as in [P, Theorem 3.2]. RUP steps cost
at most *n* lines, PR steps are handled by Lemma S1, and deletions cost
nothing because *F* is kept. ∎

## Two corollaries, one at each end

**Corollary S3 (near-total witnesses).** Let *F* be unsatisfiable. If τ
leaves *u* variables unassigned, then (*C*, τ) has a closing tree with
2^*u* leaves. So a PR step whose witness leaves at most *u* variables
unassigned costs at most 2^*u*(*n* + 1) lines in Theorem S2.

*Proof.* Query all *u* unassigned variables. At each leaf, τ ∪ β′ is a
total assignment, so it falsifies a clause of the unsatisfiable *F*, and
the leaf is closed by (2). ∎

The case *u* = 0 is the familiar observation that a total witness is
useless on an unsatisfiable formula: the step is RUP. I have not found
the general case stated, though it is simple enough that it may be
folklore.

**Corollary S4 (small discrepancy, full-rank systems).** Let *F* encode a
linear system over GF(2) of full column rank, with every equation on at
most *a* variables. If τ has discrepancy *d*, then (*C*, τ) has a closing
tree with at most 2^(*d*+*a*−1) leaves.

*Proof.* Let *Y* = dom τ ∖ vars(*C*), with |*Y*| = *d*, and query *Y* first.

1. **The flip set for this branch.** For an assignment β to *Y*, let
   *L*_β be the set of variables of vars(*C*) ∪ *Y* on which α ∪ β differs
   from τ. It contains the clause variables τ flips, so it is nonempty.
2. **A detecting equation.** By full rank, some equation *j* meets *L*_β
   in an odd number of variables. Query its at most *a* − 1 variables
   outside vars(*C*) ∪ *Y*.
3. **The leaf is closed.** Let σ be α ∪ β ∪ β″ on the equation's
   variables.
   * If σ violates *j*, the leaf is closed by (1).
   * Otherwise σ satisfies *j*. Flipping *L*_β turns σ into τ ∪ β″ on
     *j*'s variables, and an odd number of flips violates *j*. So the
     leaf is closed by (2). ∎

**Corollary S5 (on [P]'s family).** Let *F* satisfy the conclusion of [P,
Theorem 1.1] (random 4-regular 3-XOR, full rank, Res(*F*) ≥ 2^(*cn*)).
Every keep-*F* DPR⁻ refutation of *F*, each of whose non-RUP PR steps has
a witness with discrepancy at most δ or with at most δ unassigned
variables, has at least 2^(*cn* − δ − *O*(log *n*)) lines.

*Proof.* Both corollaries give closing trees of size at most 2^(δ+2).
Apply Theorem S2. ∎

## Small formulas, by brute force

[`pr_simulation_check.py`](pr_simulation_check.py) finds clauses of
widths 1–3 that are PR but not RUP for *F* on small unsatisfiable
formulas. For each such clause it keeps up to four witnesses with the
smallest domains and four with the largest. For each (clause, witness)
pair it builds Corollary S3's derivation and checks every line by
unit propagation: one RUP leaf per assignment to the unassigned
variables, then resolution up the tree to *C*. Output is in
[`pr-simulation-check.txt`](pr-simulation-check.txt).

| Formula | Pairs | Derivations verified | Discrepancy | Unassigned | Most lines |
|---|---:|---:|---:|---:|---:|
| Tseitin *K*₄ | 608 | 608 | 0–3 | 1–5 | 63 |
| Tseitin prism | 384 | 384 | 3–4 | 3–4 | 31 |
| Tseitin *K*₃,₃ | 4,992 | 4,992 | 0–5 | 1–8 | 511 |
| 4-regular 3-XOR, *n* = 6 (3 samples) | 96 each | 96 each | 0–4 | 1–5 | 63 |
| 4-regular 3-XOR, *n* = 9 (2 samples) | 560, 464 | all | 0–7 | 1–8 | 511 |

The Remark 3.4(3) example also behaves as stated: *C* is PR for *F*, and τ
satisfies *F*, so overwrite detection fails there. These formulas are
small sanity checks of the mechanism, not evidence about large *n*.

## What remains

1. **The middle.** Corollary S5 leaves out witnesses with both large
   discrepancy and many unassigned variables. A closing tree with
   2^(*n* − |*C*|) leaves always exists: query everything, and α ∪ β is
   total. The open question is whether every PR witness in a keep-*F*
   refutation of [P]'s family has a closing tree of size 2^(*o*(*n*)). A
   witness with no small closing tree would be a genuinely new kind of
   PR step.
2. **Does a refutation ever need the middle?** Lemma T3 in
   [`tseitin-pr-narrow.md`](tseitin-pr-narrow.md) and Proposition 10 in
   [`one-step-bound.md`](one-step-bound.md) say that witnesses for narrow
   clauses are near-empty or near-total, which are exactly the two ends
   covered here. However, both results are proved only for Γ = *F*, the
   first step. Later steps propagate through derived clauses, so their
   witnesses are not yet constrained. Extending that localization to
   Γ ⊋ *F*, even for derived clauses of bounded width, would make
   narrow-clause PR⁻ refutations of [P]'s family exponentially long.
3. **Wide clauses.** Theorem S2 has no width condition, but the
   localization behind point 2 does. Wide PR clauses would need a
   different argument, as they do in [P].
4. **Keep-*F*.** Like [P], everything here assumes the input clauses are
   never deleted. [P, Remark 3.4(2)] shows that deleting them is a real
   difference, not a technicality.

Point 2 is the natural next step. It connects the localization lemmas
from the one-step work to [P]'s size bound.
