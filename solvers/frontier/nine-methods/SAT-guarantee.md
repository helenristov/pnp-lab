# When majority voting finds a satisfying assignment

**Working analysis pending independent review.** This is the majority guarantee from LockLab’s dense SAT study. The following argument assumes independent clause draws and sufficient memory. It concerns [the vote and check](../recognizers.py). The full solver also runs earlier polynomial-time stages.

## Models and guarantee

Fix n ≥ 3 and m. Treat each formula as an ordered list of m ordered triples. A clause draws three different variable indices uniformly and then assigns independent fair literal signs. Clauses are independent and repetitions are allowed. Let **U** be this distribution conditioned on the formula having at least one satisfying assignment. Under **P**, draw a uniform assignment first and then sample clauses independently and uniformly from those satisfied by that assignment. For a fixed assignment exactly seven sign patterns per triple qualify. The planted law P gives formulas with multiple assignments more weight.

For each variable take its more frequent sign across the entire original list. Ties are broken toward false. Verify the resulting assignment against all original clauses. Return SAT with that assignment if every clause passes and UNKNOWN otherwise. No part of the voting procedure sees a generator label or a planted assignment. This is the classical majority vote with a separate verification step.

**Guarantee.** The vote plus check uses O(n + m) word operations with word size sufficient for the variable indices and counts. It needs O(n) additional counters and assignment bits when the input can be read twice. Its bit complexity is polynomial. Every SAT result is sound on every well-formed input. For either distribution it finds an assignment with probability tending to one whenever a m/n − ln n tends to positive infinity, for

    a = 3(1 − 4√3/7) = 0.030770044... .

In particular the conclusion holds for m = round(c n^(3/2)) for every fixed c > 0, and also for larger m. The guarantee also holds when m ≥ 33 n ln n for all sufficiently large n. The coefficient 33 is a convenient sufficient condition, with no claim of sharpness. A guarantee of success with high probability permits abstentions on individual satisfiable inputs.

### Proof for P

Fix an assignment s and one variable. A clause includes the variable with probability 3/n. Conditional on inclusion, the sign made true by s occurs in four of the seven allowed patterns. The sign made false occurs in three. For that clause let X be +1 for the agreeing sign, −1 for the other and zero when absent. Thus the respective probabilities are 12/(7n), 9/(7n) and 1 − 3/n. With t = ln(4/3)/2,

    E exp(−tX) = 1 − 3/n + [12 exp(−t) + 9 exp(t)]/(7n)
               = 1 − a/n.

If the vote fails on that variable or ties, the sum of its independent contributions is nonpositive. Markov's inequality applied to the product of exp(−tX) bounds this probability by (1 − a/n)^m. A union bound over variables, with every tie counted against recovery, gives

    Pr_P[no verified assignment from voting] ≤ n exp(−a m/n).

This bound is uniform in the planted assignment. Finding another satisfying assignment also counts as success.

### Transfer to U

Let Z(F) count satisfying assignments. The probability of an ordered formula under P is proportional to Z(F), since the clause pool has the same size for every assignment. Under U each satisfiable ordered formula has the same weight. Consequently

    P(F) = Z(F) U(F) / E_U Z.

For any event E depending only on the formula, U(E) = E_P[1_E/Z] / E_P[1/Z] ≤ P(E) E_P Z, using Z ≥ 1 on the support and Jensen's inequality.

For any other assignment at distance d from the planted assignment, the chance that one random planted clause excludes it is

    q_d = (1 − binom(n−d,3) / binom(n,3)) / 7 ≥ d/(7n).

Indeed, when the triple meets a differing variable, exactly one of the seven allowed sign patterns falsifies the other assignment. The chance of such a meeting is at least the chance the first variable differs. Summing over alternatives gives

    E_P Z = 1 + sum over d = 1,...,n of binom(n,d) (1−q_d)^m
          ≤ (1 + exp(−m/(7n)))^n.

Putting these bounds together gives

    Pr_U[UNKNOWN from voting] ≤ min(1, n exp(−a m/n) (1 + exp(−m/(7n)))^n).

The extra factor tends to one in the stated density regime, since 1/7 > a. Also Pr_P[Z > 1] ≤ E_P Z − 1 tends to zero. The same is true under U by the event bound. This proves the transfer and typical uniqueness, without assuming it.

## How this applies to Frontier

The triples in these models have distinct variables. Normalization therefore preserves their signed occurrence counts. If all earlier stages finish with a certificate, the result is already decided. Otherwise, the pipeline tries the vote on the remaining components. When simplification or splitting changes the problem and a component declines, it also tries the complete normalized formula. Thus an assignment that passes the original vote is sufficient for a direct SAT result in the default order. Every proposed full key must satisfy the original input.

## Why the guarantee has limits

The clauses (1,2,3), (−1,−2,−3), (−1,−2,3), (−1,2,−3) and (1,−2,−3) have a satisfying assignment 100. Yet every variable has a negative majority and the candidate 000 fails the first clause. Repeating clauses and using disjoint copies preserves the failure at arbitrarily high densities. The verifier rejects that candidate. The vote has no UNSAT branch.

The result does not cover fixed density 4.26 or 5 as n grows. The 4-to-3 bias also requires the specified sign distribution. Selective filtering or differently weighted signs need a separate argument.

## Prior work

- Abraham D. Flaxman, [Algorithms for Random 3-SAT](https://www.math.cmu.edu/users/adf/research/rand-sat-algs.pdf#page=4), Theorem 7. Classical majority vote in the dense planted model.
- Amin Coja-Oghlan, Michael Krivelevich and Dan Vilenchik, [Why almost all k-CNF formulas are easy](https://www.wisdom.weizmann.ac.il/~vilenchi/papers/2007/UniformSAT.pdf), Sections 2 and 2.2. Uniform satisfiable and planted distributions, their relation at high density and majority vote. The present calculation uses independent draws with replacement explicitly.
