# One PR step cannot certify a first move cheaply on Paper 04's family

*Draft proof, 28 December 2026. Not independently reviewed. It uses only
the four properties of Paper 04's Theorem 1, which is itself a working
paper pending review.*

## Statement

Let *F* be a strict 3-CNF on variables *x*₁,…,*x*ₙ with Paper 04's rows:
for each *i*, rows of the two owned types

  *A*ᵢ = (*x*ᵢ ∨ ¬*x*ⱼ ∨ ¬*x*ₖ),  *B*ᵢ = (¬*x*ᵢ ∨ *x*ⱼ ∨ ¬*x*ₖ),

plus extra rows with an odd number of positive literals. Assume *F*
satisfies, for some δ > 0 with δ*n* ≥ 4:

1. **(Expansion)** every set *S* of 1 ≤ *t* ≤ δ*n* rows touches more than
   7*t*/4 variables;
2. **(Girth)** the clause–variable incidence graph has girth greater than
   4, so no two rows share two variables (Paper 04 gives girth > 10);
3. **(Owners)** every *U* ⊆ [*n*] with 1 ≤ |*U*| ≤ ⌊*n*/8⌋ contains an
   owner *u* with a *B*ᵤ row whose two partners lie outside *U* (Paper 04
   gives two such rows of each type);
4. **(Uniqueness)** all-ones is the only model of *F*.

Paper 04's Theorem 1 shows that these hold with probability 1 − o(1)
after deleting at most ⌊√*n*⌋ rows on short cycles (δ = 2⁻⁵⁶).

> **Theorem.** For every *i*, every PR witness ω for adding the unit
> clause (*x*ᵢ) to *F* sets all its variables to 1, and sets more than
> ⌊*n*/8⌋ of them. So its discrepancy is at least ⌊*n*/8⌋.
>
> In particular (*x*ᵢ) is not RAT, and no SPR step adds it.

Here a PR witness for clause *C* = (*x*ᵢ) is an assignment ω with
ω(*x*ᵢ) = 1 and *F*|α ⊢₁ *F*|ω for α = {*x*ᵢ = 0} (Heule, Kiesl &
Biere). Its discrepancy is |dom(ω) \ {*x*ᵢ}| (Buss & Thapen 2021,
Sec. 3.2).

## Proof

**Lemma 1 (propagation from few literals is silent).** Let *A* be a
consistent set of literals.

(a) If |*A*| ≤ 2, unit propagation on *F* ∧ *A* does not reach a
conflict.

(b) If |*A*| = 3, it reaches a conflict only if *A* falsifies some row
*r*′ outright, so that *r*′ is the clause ¬*A*.

*Proof.* *F* has no unit clauses. Suppose propagation from *A* fires
implying rows *r*₁, *r*₂, … in order. When *r*ₚ fires, all its literals
but one are false under *A* and the earlier implied literals, so it adds
at most one new variable. Hence the first *p* implying rows touch at most
|*A*| + *p* variables. If at least four rows fire, apply expansion
(4 ≤ δ*n*) to the first four: they touch more than 7 variables, but at
most |*A*| + 4 ≤ 7. So at most 3 rows fire.

Suppose a conflict occurs: some row *r* is false. Let *S* be the fired
rows together with *r*. Then |*S*| = *p* + 1 ≤ 4 ≤ δ*n*, and *S* touches at
most |*A*| + *p* variables, since *r* adds none. Expansion gives
7(*p* + 1)/4 < |*A*| + *p*, that is, 3*p* < 4|*A*| − 7.

* |*A*| ≤ 2: no *p* ≥ 0 satisfies this, so there is no conflict.
* |*A*| = 3: *p* ≤ 1. If *p* = 1, the two rows of *S* touch at most 4
  variables between them. With 6 literal slots, they share at least 2
  variables, which girth rules out. So *p* = 0: the row *r* is false under
  *A* alone, and its three variables are those of *A*. ∎

**Corollary.** Let *c* be a row that does not contain the literal *x*ᵢ.
Let *R* be what remains of *c* after deleting a set of its variables that
is nonempty and includes *x*ᵢ if *c* mentions it. So |*R*| ≤ 2 and *R*
does not mention *x*ᵢ. Then *R* is **not** RUP from *F* ∧ ¬*x*ᵢ.

*Proof.* Take *A* = {¬*x*ᵢ} ∪ ¬*R*, consistent because *R* does not
mention *x*ᵢ. If |*R*| ≤ 1, part (a) applies. If |*R*| = 2, by part (b) a
conflict needs a row *r*′ = (*x*ᵢ ∨ *R*). *r*′ ≠ *c*, because *c* does
not contain *x*ᵢ, and yet *r*′ and *c* share the two variables of *R*.
Girth rules this out. ∎

**Lemma 2 (a PR witness is an autarky).** Every PR witness ω for (*x*ᵢ)
satisfies every row that contains a variable of dom(ω).

*Proof.* Let *c* contain a variable of dom(ω), and suppose ω does not
satisfy *c*. Then *c* does not contain the literal *x*ᵢ, since ω(*x*ᵢ) = 1,
and *c* has a literal falsified by ω. So in *F*|ω it reduces to its part
*R* outside dom(ω). This *R* is as in the corollary, since dom(ω) contains
*x*ᵢ and at least one variable of *c*. PR
requires *R* to be RUP from *F*|α, which is the same as unit propagation
on *F* ∧ ¬*x*ᵢ ∧ ¬*R* reaching a conflict. If *R* is empty, this asks
*F* ∧ ¬*x*ᵢ to propagate to a conflict, which part (a) excludes.
Otherwise the corollary excludes it. Either way this is a contradiction. ∎

So ω is an **autarky** of *F*: it satisfies every row it touches.

**Lemma 3 (the autarky is all ones).** If an autarky ω of *F* exists, it
agrees with all-ones.

*Proof.* The rows that ω touches are satisfied by ω. The other rows do
not mention dom(ω) and are satisfied by all-ones. So ω combined with
all-ones on the other variables is a model, which by uniqueness is
all-ones. ∎

**Proof of the theorem.** Let *W* = dom(ω). By Lemmas 2 and 3, ω is 1 on
*W*. Suppose |*W*| ≤ ⌊*n*/8⌋. By the owner property there is *u* ∈ *W* with
a row *B*ᵤ = (¬*x*ᵤ ∨ *x*ⱼ ∨ ¬*x*ₖ) with *j*, *k* ∉ *W*. ω sets ¬*x*ᵤ false and
leaves *x*ⱼ, *x*ₖ unassigned, so it touches *B*ᵤ without satisfying it,
which contradicts Lemma 2. Hence |*W*| ≥ ⌊*n*/8⌋ + 1, and the discrepancy
|*W*| − 1 is at least ⌊*n*/8⌋. RAT and SPR witnesses have discrepancy 0. ∎

## Remarks

* **Scope.** This is about *one* PR step whose clause is a unit, added
  to *F* itself. It says nothing about proofs that first add lemmas.
  After lemmas, *F* changes, and Lemma 1 can fail. Nor does it say
  anything about the size of PR⁻ proofs. By Buss & Thapen Thm 20, a step
  of discrepancy *d* can be simulated in SPR at cost up to 2^*d*, so the
  theorem says the cheap simulation route is closed for this step, not
  that every route is.
* **Where the work is.** Lemma 1 is the only place the expansion and
  girth are used, and it is short. The size bound comes entirely from
  Paper 04's owner property. The mechanism is that when propagation from
  a few literals is silent, the PR condition for a unit collapses to "the
  witness is an autarky". That is close to the known description of PR
  through conditional autarkies (Heule, Kiesl & Biere), and may be
  folklore. I did not find it stated for this setting. Note 04's safe
  groups are LockLab's own autarky notion.
* **Not tight.** At *n* = 120 the measured minima are 85–96% of *n*, far
  above *n*/8. A stronger version would bound the smallest all-ones
  autarky containing *x*ᵢ. The extra rows' odd-sign pattern looks like
  the tool for that, as in Paper 04's "distant assignments" argument.
* **Possible extensions.** Clauses *C* of constant width rather than
  units, using girth > 10 to handle larger assumption sets in Lemma 1.
  And SR steps (substitution moves *x*ᵢ ↦ ±*x*ⱼ), where the witness is a
  substitution and Lemma 3 needs replacing.

## What the computation shows

The theorem needs δ*n* ≥ 4, so *n* ≥ 2⁵⁸. The formulas that can be
sampled are far from that regime. Checked on one formula per size, with 4
targets each, without short-cycle deletion:

| n | Remainders *R* (\|*R*\| = 2) that are RUP from *F* ∧ ¬*x*ᵢ | Variable pairs in two or more rows (4-cycles) | Minimal witness: all ones | an autarky |
|---:|---:|---:|---:|---:|
| 60 | 98% | 1,552 | 4 of 4 | 0 of 4 |
| 80 | 95% | 2,386 | 4 of 4 | 0 of 4 |
| 120 | 81% | 3,880 | 4 of 4 | 0 of 4 |
| 240 | 33% | 6,545 | – | – |

At these sizes Lemma 1 fails badly: most remainders are RUP, so the
minimal witnesses are all ones but are not autarkies. Its failure rate
falls as *n* grows, from 98% to 33%, as the lemma predicts it must
eventually. The measured minima (34–114 extras, 58–96% of the variables)
are therefore finite-size data, consistent with the theorem's direction
but not a test of it. The statement that applies to any formula is the
lemma chain itself: wherever propagation from three literals is silent
and no two rows share two variables, a PR witness for a unit is an
all-ones autarky.

Measured by [`paper04_pr.py`](paper04_pr.py); the table above by a
scratch check of the same formulas (seed 0, targets as in
[`paper04-pr-bigcap-summary.md`](paper04-pr-bigcap-summary.md)).
