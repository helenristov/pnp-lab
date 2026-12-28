# One PR step cannot certify a first move cheaply on Paper 04's family

*Draft proof, 28 December 2026, with a targeted literature check the same
day (see Remarks), strengthened the same day to Theorem 2, with its random hypothesis
proved in Lemma 6, and extended the same day to an unsatisfiable variant
(Theorem 3). Not independently reviewed. Everything rests on properties
of Paper 04's Theorem 1, which is itself a working paper pending
review.*

## Statement

Let *F* be a strict 3-CNF on variables *x*₁,…,*x*ₙ with Paper 04's rows:
for each *i*, rows of the two owned types

  *A*ᵢ = (*x*ᵢ ∨ ¬*x*ⱼ ∨ ¬*x*ₖ),  *B*ᵢ = (¬*x*ᵢ ∨ *x*ⱼ ∨ ¬*x*ₖ),

plus extra rows with an odd number of positive literals. Paper 04's
Theorem 1 gives four properties; the proofs below use the last three:

1. **(Expansion)** every set *S* of 1 ≤ *t* ≤ δ*n* rows touches more than
   7*t*/4 variables (not needed here; an earlier draft used it in
   Lemma 1, but girth suffices);
2. **(Girth)** the clause–variable incidence graph has girth greater than
   8, so no cycle uses four or fewer rows, and in particular no two rows
   share two variables (Paper 04 gives girth > 10);
3. **(Owners)** every *U* ⊆ [*n*] with 1 ≤ |*U*| ≤ ⌊*n*/8⌋ contains an
   owner *u* with a *B*ᵤ row whose two partners lie outside *U* (Paper 04
   gives two such rows of each type);
4. **(Uniqueness)** all-ones is the only model of *F*.

Paper 04's Theorem 1 shows that these hold with probability 1 − o(1)
after deleting at most ⌊√*n*⌋ rows on short cycles.

> **Theorem 1.** For every *i*, every PR witness ω for adding the unit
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
|*A*| + *p* variables.

**Forest count.** Any *t* ≤ 4 rows form a forest in the incidence
graph, since a cycle through them would use at most 4 rows and so have
length at most 8. If the rows touch *v* variables, the forest has *t* + *v*
vertices, *c* ≥ 1 components and 3*t* edges, and a forest has as many
edges as vertices minus components, so 3*t* = *t* + *v* − *c* and
*v* = 2*t* + *c* ≥ 2*t* + 1.

If at least four rows fire, the first four touch at least 9 variables,
but at most |*A*| + 4 ≤ 7. So at most 3 rows fire. Suppose a conflict
occurs: some row *r* is false. Let *S* be the fired rows together with
*r*. Then |*S*| = *p* + 1 ≤ 4, and *S* touches at most |*A*| + *p*
variables, since *r* adds none. The forest count gives
2(*p* + 1) + 1 ≤ |*A*| + *p*, that is, *p* ≤ |*A*| − 3.

* |*A*| ≤ 2: no *p* ≥ 0 satisfies this, so there is no conflict.
* |*A*| = 3: *p* = 0, so the row *r* is false under *A* alone, and its
  three variables are those of *A*. ∎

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

**Proof of Theorem 1.** Let *W* = dom(ω). By Lemmas 2 and 3, ω is 1 on
*W*. Suppose |*W*| ≤ ⌊*n*/8⌋. By the owner property there is *u* ∈ *W* with
a row *B*ᵤ = (¬*x*ᵤ ∨ *x*ⱼ ∨ ¬*x*ₖ) with *j*, *k* ∉ *W*. ω sets ¬*x*ᵤ false and
leaves *x*ⱼ, *x*ₖ unassigned, so it touches *B*ᵤ without satisfying it,
which contradicts Lemma 2. Hence |*W*| ≥ ⌊*n*/8⌋ + 1, and the discrepancy
|*W*| − 1 is at least ⌊*n*/8⌋. RAT and SPR witnesses have discrepancy 0. ∎

## Strengthening: the only witness is the model itself

The ⌊*n*/8⌋ comes only from the range of the owner property. The lemma
chain already says more: the witness is an all-ones autarky, and which
sets carry all-ones autarkies can be read off a directed graph.

**The closure graph.** Let *D* be the directed graph on the variables
with an edge *a* → *p* whenever some row has exactly one positive
literal *x*ₚ and the negative literal ¬*x*ₐ. (Rows *A*ᵢ give *j* → *i* and
*k* → *i*; rows *B*ᵢ give *i* → *j* and *k* → *j*; extra rows with three
positive literals give no edges.) Call *W* **closed** if no edge leaves it.

**Lemma 4.** All-ones on *W* is an autarky of *F* exactly when *W* is
closed. So the smallest all-ones autarky containing *x*ᵢ is all-ones on
reach(*i*), the set of variables *D* reaches from *i*.

*Proof.* All-ones on *W* satisfies a row exactly when one of the row's
positive literals has its variable in *W*. Rows with three positive
literals are satisfied as soon as they are touched. A row with one
positive literal *x*ₚ is touched and unsatisfied exactly when one of its
negative variables lies in *W* and *p* does not, which is an edge leaving
*W*. ∎

**Lemma 5 (no small closed sets, and no small open complements).** Under
Paper 04's owner property with two external rows of **each** type
(its Theorem 1, property 3), every nonempty closed *W* ≠ all variables
has ⌊*n*/8⌋ < |*W*| < *n* − ⌊*n*/8⌋.

*Proof.* The lower bound is the proof of Theorem 1 above, using a *B*
row. For the upper bound, let *U* be the complement, with
1 ≤ |*U*| ≤ ⌊*n*/8⌋. An owner *u* ∈ *U* has a row
*A*ᵤ = (*x*ᵤ ∨ ¬*x*ⱼ ∨ ¬*x*ₖ) with *j*, *k* ∉ *U*, so *j* ∈ *W*, and the edge
*j* → *u* leaves *W*. ∎

> **Theorem 2.** Assume properties 2–4, with property 3 for both types,
> and (5) (proved for Paper 04's random formulas in Lemma 6): *D* has no closed set *W* with ⌊*n*/8⌋ < |*W*| < *n* − ⌊*n*/8⌋.
> Then for every *i* the only PR witness for (*x*ᵢ) is the model itself:
> all *n* variables set to 1. Its discrepancy is exactly *n* − 1, and the
> bound is attained.

*Proof.* By Lemmas 2 and 3 a witness ω is all-ones on *W* = dom(ω) and
an autarky, so *W* is closed by Lemma 4, and contains *i*. By Lemma 5 and
(5), *W* is all variables. Conversely, a model containing *x*ᵢ is a PR
witness for (*x*ᵢ) (ATVA 2019, Thm 18). ∎

So, under these hypotheses, *any* single PR step that adds a first unit
must, in effect, write down the whole satisfying assignment.

**Lemma 6 (hypothesis (5) holds with high probability).** Sample
Paper 04's rows (its Section 2: for each owner *i*, eight rows of each
type, each with a fresh uniform ordered pair of distinct partners from
[*n*] \ {*i*}, plus 20*n* extra rows, all 36*n* draws independent). Then
with probability at least 1 − *e*^(−2.9*n*), for all large *n*, every *W*
with ⌊*n*/8⌋ < |*W*| < *n* − ⌊*n*/8⌋ has more than *n*/40 row draws with an
edge of *D* leaving *W*. So deleting at most ⌊√*n*⌋ rows, as Paper 04
does, leaves every such *W* non-closed once *n* > 1600, and (5) holds for
the resulting formula.

*Proof.* Fix *W* with |*W*| = *rn*; then 1/8 < *r* ≤ 7/8. Call a row draw
**violated** if it has one positive literal *x*ₚ with *p* ∉ *W* and a
negative variable in *W*, that is, an edge leaving *W*. Use only two
kinds of draws, which are independent:

* the 8(1 − *r*)*n* rows *A*ᵢ = (*x*ᵢ ∨ ¬*x*ⱼ ∨ ¬*x*ₖ) with owner *i* ∉ *W*.
  Such a row is violated when *j* or *k* lies in *W*. It is not violated
  with probability *q* = (*u* − 1)(*u* − 2)/((*n* − 1)(*n* − 2)) ≤ (1 − *r*)²,
  where *u* = (1 − *r*)*n*;
* the 8*rn* rows *B*ᵢ = (¬*x*ᵢ ∨ *x*ⱼ ∨ ¬*x*ₖ) with owner *i* ∈ *W*. Such a
  row is violated when *j* ∉ *W*. It is not violated with probability
  *q* = (*rn* − 1)/(*n* − 1) ≤ *r*.

These 8*n* draws are independent, so the probability that none is
violated is at most exp(*n*·*g*(*r*)), where
*g*(*r*) = 16(1 − *r*) ln(1 − *r*) + 8*r* ln *r*. Both terms are convex,
so on [1/8, 7/8] the maximum of *g* is at an endpoint:
*g*(1/8) ≈ −3.949 and *g*(7/8) ≈ −5.094.

For at most *m* = ⌊*n*/40⌋ violated draws, choose the set *S* of
draws that may be violated. All draws outside *S* are not violated, with
probability at most exp(*n* *g*(*r*)) / min(*q*)^|*S*|. With *u* ≥ *n*/8 and
|*W*| > *n*/8, each *q* is at least 1/65 for large *n* (*n* ≥ 1,361
suffices, since the limits are 1/64 and 1/8). Hence

  P(at most *m* violated) ≤ (*m* + 1)·C(8*n*, *m*)·65^*m*·exp(*n* *g*(*r*)).

Since C(8*n*, *m*) ≤ (320*e*)^(*n*/40), the exponent per *n* is at most
(ln 320 + 1)/40 + (ln 65)/40 − 3.949 < −3.67. A union bound over at most
2^*n* sets *W* adds ln 2 and leaves −2.98 < −2.9. ∎

This mirrors Paper 04's own Section "Distant assignments violate more
rows than can be deleted", which handles assignments at distance more
than *n*/8 from all-ones by the same union bound over 2^*n* sets; the
deletion step is accounted for the same way. The constants are
recomputed in [`closure_check.py`](closure_check.py).

> **Corollary 2.** With probability 1 − *o*(1), Paper 04's formula (after
> its deletion step) satisfies every hypothesis of Theorem 2. So for all
> large *n*, for every *i* the only PR witness for (*x*ᵢ) is the full
> model, of discrepancy *n* − 1.

*Proof.* Paper 04's Theorem 1 gives properties 2–4, with two external
rows of each type, with probability 1 − *o*(1) after the deletion of at
most ⌊√*n*⌋ rows. Lemma 6 gives (5) on the same draws with probability
1 − *o*(1), after any such deletion. Intersect. ∎

Paper 04 also shows that for every large *n* a sample exists with all
36*n* rows kept and its four properties. Lemma 6 fails with probability
*e*^(−Ω(*n*)), smaller than the constant lower bound on that event, so
such samples also satisfy (5).

**Computed.** [`closure_check.py`](closure_check.py) builds *D* for the
generator's formulas (3 seeds each at *n* = 20, 40, 60, 80, 120, 240,
500, 1000). In all 24, *D* is strongly connected, so reach(*i*) is every
variable for every *i*, and all-ones on it is an autarky. This part of
the picture needs no asymptotics: on every sampled formula the smallest
all-ones autarky containing any *x*ᵢ is the full model. What fails at
these sizes is Lemma 1, which is why the measured minimal witnesses
(58–96% of the variables) are smaller and are not autarkies.

## An unsatisfiable variant: no unit clause is PR

Add to *F* a nonempty set *N* of rows with no positive literal, such as
one row (¬*x*ₐ ∨ ¬*x*_b ∨ ¬*x*_c), and let *F*′ = *F* ∪ *N*. All-ones is
*F*'s only model and falsifies every row of *N*, so *F*′ is
unsatisfiable. It is the kind of formula a refutation lower bound is
about.

Lemmas 1 and 2 and the corollary use nothing about *F* except that it
has no unit clauses and incidence girth > 8. Their proofs also work for
a unit (ℓ) of either sign, with *x*ᵢ replaced by ℓ: Lemma 2 needs only
that a row not satisfied by ω does not contain ℓ.

> **Theorem 3.** Let *F* satisfy properties 3 (for both types) and 4 and
> hypothesis (5), and let *F*′ = *F* ∪ *N* have incidence girth > 8. Then
> no unit clause, (*x*ᵢ) or (¬*x*ᵢ), is PR with respect to *F*′. In
> particular none is RUP, RAT or SPR, so a PR⁻ refutation of *F*′
> cannot begin by adding a unit clause.

*Proof.* Let ω be a PR witness for (ℓ) with respect to *F*′. By Lemma 2
applied to *F*′, ω is an autarky of *F*′. It touches only rows of *F*′,
and the rows of *F* among them are satisfied, so ω is an autarky of *F*,
and by Lemma 3 it is all ones on *W* = dom(ω). If ℓ = ¬*x*ᵢ, then
ω(*x*ᵢ) = 0, a contradiction. If ℓ = *x*ᵢ, then *W* contains *i* and is
closed in *D* by Lemma 4. (Rows of *N* have no positive literal and add
no edges, so *D* is the same for *F* and *F*′.) By Lemma 5 and (5), *W*
is every variable. Then ω touches the rows of *N* and, setting all
their variables to 1, falsifies them, contradicting that ω is an
autarky of *F*′. ∎

Theorem 2 said that on *F* the only witness is the model. On *F*′ there
is no model, and so there is no witness. This is condition (N) of
Podgorski's criterion, "narrow redundant clauses are RUP", at width 1,
in its strongest form: no width-1 clause is redundant at all.

**Probability.** Take *N* to be one all-negative row on a uniform
triple, independent of *F*. Properties 3 and 4 and hypothesis (5) are
about *F* alone and hold with probability 1 − *o*(1) (Corollary 2). The
new row creates a cycle of at most 4 rows only if two of its variables
are joined in *F* by a path through at most 3 rows. For a fixed
variable, the expected number of variables reached that way is bounded
by a constant independent of *n*, since each variable lies in a bounded
expected number of rows. So this happens with probability *O*(1/*n*),
and with probability 1 − *o*(1) every hypothesis of Theorem 3 holds.

**What this does not give.** Theorem 3 controls a first step that adds
a unit. A refutation can begin with a clause of width 2 or more, and
after its first lemma the formula is no longer *F*′. The next section's
width-2 and width-3 analysis is the natural continuation, since
Podgorski's criterion needs (N) up to the width it is meant to bound.

## Short clauses and substitution steps: how far the argument reaches

**Lemma 1 for up to five literals.** With girth > 10, the forest
count in Lemma 1 extends to any 5 rows (a cycle needs at least 6). If
five rows fire, they touch at least 11 variables but at most
|*A*| + 5 ≤ 10, so at most 4 fire. A conflict from *A* then involves *p*
fired rows and one falsified row, *p* + 1 ≤ 5 rows touching
2(*p* + 1) + *c* variables, with *c* ≥ 1 components, while at most
|*A*| + *p* are available. So *p* ≤ |*A*| − 3, and for |*A*| ≤ 5:

> unit propagation from *A* conflicts exactly when ¬*A* contains a
> **row tree**: the resolvent of at most |*A*| − 2 rows that pairwise
> share at most one variable and are linked in a tree (|*A*| = 3: a row;
> |*A*| = 4: a row, or the resolvent of two rows on their one shared
> variable; |*A*| = 5: also chains and stars of three rows).

**Clauses of width 2 or 3.** Lemma 2's argument then gives the
following conditional statement. Let *C* contain a positive literal
(otherwise *F* ∧ *C* is unsatisfiable and *C* is not PR). If a PR witness
ω assigns every variable of *C*, and no clause *C* ∨ *R*, for *R* a
remainder of a row as in the corollary, contains a row tree, then ω is
an autarky, hence all ones, hence (by Lemmas 4–5 and (5)) the full
model. Two gaps remain before this is a theorem about all witnesses for
short clauses:

1. a witness may leave some variables of *C* unassigned; rows
   containing the negation of such a literal are then satisfied by α
   and impose nothing, so the autarky argument breaks on them;
2. clauses *C* that sit next to a row tree (for example, a resolvent of
   two rows minus a literal) are exempt, and for those a small witness
   may exist.

Both are local conditions, so a counting argument over the random
formula may bound them, but that is not done.

**Substitution (SR) steps.** For a unit (*x*ᵢ), an SR witness is a
substitution σ with σ(*x*ᵢ) = 1 that may map other variables to
literals. The autarky argument does not carry over: a touched row *D*
becomes a clause *D*σ of up to three literals, so the assumption set has
four literals, and *D*σ need not be satisfied. It only needs to be RUP,
which by the five-literal lemma means that *x*ᵢ ∨ *D*σ contains a row or
a two-row resolvent. A substitution that maps rows onto rows (a symmetry
of *F* composed with *x*ᵢ ↦ 1) passes this test, so a lower bound on SR
witnesses needs, at least, that *F* has no symmetries of small support.
Paper 04 is itself about one-step substitutions (constants and copies
*x*ᵢ ↦ ±*y*), and its owner and new-clause counts look like the right tool;
I have not connected them to the SR condition.

## Remarks

* **Scope.** This is about *one* PR step whose clause is a unit, added
  to *F* itself. It says nothing about proofs that first add lemmas.
  After lemmas, *F* changes, and Lemma 1 can fail. Nor does it say
  anything about the size of PR⁻ proofs. By Buss & Thapen Thm 20, a step
  of discrepancy *d* can be simulated in SPR at cost up to 2^*d*, so the
  theorem says the cheap simulation route is closed for this step, not
  that every route is.
* **Where the work is, and what is known.** A targeted search
  (28 December 2026) found:
  * **The forward direction is known.** Kiesl, Heule & Biere (ATVA
    2019, Theorems 16–18) show that a conditional autarky gives a
    globally blocked clause, and that globally blocked clauses are PR.
    In particular an autarky containing a literal is a PR witness for
    that literal's unit. Lemma 2 is a partial **converse**: when
    propagation from a few literals is silent, every PR witness for a
    unit must be an autarky. I did not find this converse stated.
  * **The method is known.** Lemma 1 is a standard locality argument:
    from a few assigned literals, propagation stays local on formulas
    with expansion and large girth. Podgorski's width preprint (Zenodo,
    8 December 2026, not peer reviewed) uses the same kind of step for
    Tseitin formulas (its Lemmas 4.2–4.3 and Proposition 4.4). It shows
    that on large-girth graphs every narrow SPR clause is RUP, and calls
    that a partial converse of Buss & Thapen's cycle-flip symmetry. Its
    Theorem 3.1 is a general criterion, for both SPR and PR, turning
    "narrow redundant clauses are RUP" into a width lower bound for
    refutations that keep the input clauses. It recasts the strategy of
    Buss & Thapen's RAT⁻ lower bound (their Theorem 5.3). The preprint
    explicitly leaves PR witnesses that assign variables outside the
    clause open.
  * **What seems to be new here.** The setting and the quantity. Paper
    04's formula is *satisfiable*, so a PR witness for (*x*ᵢ) always
    exists (the model), and statements of the form "narrow PR clauses
    are RUP" are false for it. The theorem instead bounds the witness
    *size*: every witness is an all-ones autarky with more than ⌊*n*/8⌋
    variables. That is a statement about exactly the large-discrepancy
    witnesses the preprint and Buss & Thapen's Thm 20 leave out. I found
    no published lower bound on PR witness size or discrepancy for any
    family.
  * **Suggested wording.** "Lemma 1 uses the standard locality of unit
    propagation on expanding formulas of large girth, as in [Buss &
    Thapen, Thm 5.3; Podgorski, Lemmas 4.2–4.3]. Lemma 2 is a partial
    converse of the fact that autarkies give PR clauses [Kiesl, Heule &
    Biere 2019, Thms 16–18]. The bound applies these to Paper 04's
    owner property."
  * **Not checked.** The search found no source stating Lemma 2, but a
    folklore observation may sit unstated inside a proof. Before
    claiming it, ask someone working on PR lower bounds.
* **Toward refutations.** Theorem 3 is the first piece: on the
  unsatisfiable variant *F*′, no unit clause is redundant. Podgorski's Theorem 3.1 suggests how a
  refutation-level result could look: an unsatisfiable variant of Paper
  04's family, with conditions (U), (N) and (W) checked for PR. The
  obstacle is again (N) for PR: witnesses that reach outside the
  clause, which is what this theorem controls on the satisfiable family.
* **Tightness.** Theorem 2 is tight under hypothesis (5): the bound
  ⌊*n*/8⌋ becomes exactly *n* − 1, and hypothesis (5) holds with high
  probability (Lemma 6).
* **Extensions.** Short clauses and SR steps are discussed in the
  section above; both are partial.

## What the computation shows

The theorems need girth > 8 after deleting at most ⌊√*n*⌋ rows. At
sampled sizes a formula has thousands of variable pairs in two rows
(4-cycles), and the expected number of short cycles is a large constant,
so the regime is still far beyond the formulas that can be sampled. Checked on one formula per size, with 4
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

## Sources checked

* B. Kiesl, M. J. H. Heule, A. Biere. Truth assignments as conditional
  autarkies. *ATVA 2019*.
  [PDF](https://www.cs.cmu.edu/~mheule/publications/ATVA19.pdf)
  (Definition 5, Theorems 16–18).
* N. Podgorski. A width lower bound for subset propagation redundancy
  refutations of Tseitin formulas. Zenodo preprint v1.0, 8 December 2026,
  not peer reviewed.
  [PDF](https://zenodo.org/records/24883941/files/tseitin-spr-width-preprint-v1.0.pdf)
  (Theorem 3.1, Lemmas 4.2–4.3, Proposition 4.4).
* I. Bonacina, M. L. Bonet, A. Kolokolova, M. Lauria. Conditional
  autarkies: hard formulas made easy. *SAT 2026*, LIPIcs.
  [PDF](https://ilariobonacina.github.io/publications/2026-BBKL-sat.pdf)
  (upper bounds for SBC⁻ with conditional autarkies; no witness-size
  bounds).
* S. Buss, N. Thapen. DRAT and propagation redundancy proofs without new
  variables. *LMCS* 17(2), 2021. [arXiv:1909.00520](https://arxiv.org/abs/1909.00520)
  (Lemma 1.21, Theorems 5.3 and 20).
* A. Shah, J. Byrnes, J. Reeves, M. Heule. Learning short clauses via
  conditional autarkies. *FMCAD 2025*.
  [PDF](https://www.cs.cmu.edu/~jereeves/research/FMCAD25-paper.pdf)
  (found by the search; not read).
