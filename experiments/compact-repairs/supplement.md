# Mathematical supplement · Compact repairs

## Which object must be discovered?

Let $F$ be a 3-CNF formula with $n\ge 1$ variables and let $S$ be the set of satisfying assignments. The size parameter for algorithms is the ordinary explicit input length, with all variables counted. A signed target $t$ fixes one coordinate. Write $S_t$ for the keys that already satisfy it. A repair is a function on bit strings such that

$$
R(S)\subseteq S_t, \qquad R(x)=x \text{ for every } x\in S_t.
$$

Off $S$ the output is immaterial. A repair may change bits it inspected. It need not be invertible. The target is shared across all source keys. For nonempty $S$, write $d$ for Hamming distance and define

$$
\rho(F)=\min_t\max_{x\in S}\min_{y\in S_t} d(x,y).
$$

An empty inner set has cost infinity. This is the minimum possible worst-case movement without a representation bound. Choose a nearest destination separately for each source, breaking ties deterministically. A key on the target side has itself as its sole destination at distance zero. A forced target gives cost zero. The experiment uses $\rho$ restricted to targets with both sides nonempty. Every coordinate in the two reductions takes both values, so this convention makes no difference there.

## Quantifiers and computation

For a radius $r$, the unrestricted existence test is

$$
\exists t\ \forall x\ \exists y\quad
x\notin S\ \lor\ \big(y\in S_t\ \land\ d(x,y)\le r\big).
$$

The fixed target comes before the source. Allowing the choice after seeing the key would make keeping one of its current bits trivial. The test alone says nothing about the size of an implementation. In the constructions on pages 7–9, explicit linear-size circuits witness the asserted upper bounds. The lower bounds hold for arbitrary functions.

For the unrestricted repair problem, the finder receives $F$ alone, runs within a single polynomial bound on all inputs and returns $t$ and an explicit polynomial-size circuit whenever $F$ is solvable. The rule can depend on $F$. Its description may contain a stored solution, but the discovery algorithm gets no such advice. A promised runtime bound only on positive cases can also be enforced by a clock if the bounding polynomial is supplied. A formal guarantee that the returned turn is safe suffices for the reduction on page 2. No fast universal certificate checker is assumed.

## Fixed movement radius

At any fixed positive $r$, one counterexample key for each of the $2n$ signed targets certifies failure of the existential test. Check each counterexample by scanning its radius-$r$ neighborhood. This is polynomial for fixed $r$. The construction in [fixed.py](fixed.py) maps a hidden instance $H$ to a solvable instance accepting such a turn exactly when $H$ is unsatisfiable. This establishes coNP-completeness of the unrestricted decision test, including hardness on solvable inputs with both values for every bit.

By page 5, after a target is given, the existence of a destination for a *particular* source key can be checked in at most $2^r-1$ search nodes when it needs a change. That bound makes a short circuit possible at any fixed or logarithmic radius. The additional universal guarantee for all keys is the difficult part. Hardness of the decision test alone gives no hardness result for an algorithm receiving a promise that the turn exists.

## Growing movement radius and approximation

Let $p\ge 1$ and $m$ be the number of variables and clauses of the hidden 3-SAT formula. In [gate.py](gate.py) the data block has $D=p+2m+1$ bits. Two control groups have $L>D$ bits each, for $N=D+2L$ total. Page 7 uses $L=2D$. The argument extends to every larger or smaller integer $L>D$.

- If $H$ is solvable, a stored witness gives a linear-size repair costing at most $D$.
- If $H$ is impossible, the minimum worst-case cost is exactly $L+1$. A source in a pinned mode forces that many changes for any requested data value opposite its pinned value. Changing the repeated control $z$ on a pinned source either changes the other control or changes at least one original data bit, since $p\ge1$. The switch $h$ must equal $g$ on every key. Resetting both realizes the bound.
- Any repair costing less than $L$ must fix $h$ to 1. Evaluate it on the all-zero key. Both groups remain at zero. The repaired original coordinates satisfy $H$. This extraction works even if the target $h=1$ is given to the finder in the positive cases.

For a fixed integer approximation factor $C\ge1$, take $L=(C+1)D$. In the positive case any valid output within factor $C$ has worst cost at most $CD<L$. In the negative case no extracted string passes direct verification. Hence even an algorithm guaranteed to return such a repair only when a radius-$D$ repair exists would decide 3-SAT, provided its runtime is polynomial on all inputs and its output can be evaluated within a polynomial bound. The number of copies changes with $C$. A larger allowance on a *single fixed lock* can of course make repair easy.

A direct extension permits a growing approximation factor. Fix $0<\epsilon<1$, choose an integer $k>1/\epsilon$ and take $L=(3D)^k$. The output size is still polynomial for this fixed $\epsilon$. Since $N\le3L$ and $L^\epsilon>3D$,

$$
N^{1-\epsilon}D\le (3L)^{1-\epsilon}D<L.
$$

Thus a uniform guarantee of an $N^{1-\epsilon}$ factor for the worst number of changed dials would also yield a polynomial-time SAT solver. This last inference is algebraic. The small executions of [stretch.py](stretch.py) cover constant factors only.

## Interpretation

The two reductions are about different algorithmic tasks. The first concerns deciding whether a low-cost direction exists. The second concerns actually constructing an efficiently evaluable rule under a positive-case guarantee. Neither establishes an unconditional superpolynomial lower bound. The lock family is engineered so that finding an initial key is easy. It isolates the extra cost of preserving most of a source key.

The [paper](../../research-notes/LockLab-Note-10.pdf) gives the complete clause lists in symbolic form and links to the earlier work and research literature on the final page.
