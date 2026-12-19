# Proof supplement · How deep is a safe turn?

The [illustrated note](../../research-notes/LockLab-Note-12.pdf) gives the argument in brief. Here are precise claims for the split-and-unit proof system used in [Note 11](https://github.com/helenristov/pnp-lab/tree/f68c5d5b38adae2c586f5a1a007209d237255375/experiments/one-dial). The constructions use standard graph parity contradictions. We make no priority claim.

## 1. The quantity being bounded

Let $F$ be a satisfiable conjunction of clauses on $n$ Boolean variables. Every clause has exactly three distinct underlying variables. A signed target $\ell$ is **genuine** if both values of its variable occur in models of $F$ and making $\ell$ true in any model, without changing anything else, preserves satisfaction. Write $T(F)$ for these targets.

Only a clause $C=(\neg\ell\lor a\lor b)$ can be lost by that operation. A model that loses it must already satisfy $\neg\ell,\neg a,\neg b$, and conversely any such model loses it. Thus safety is equivalent to unsatisfiability of each test

$$
F_C=F\land\neg\ell\land\neg a\land\neg b.
$$

The first of these three assumptions also follows from the other two and the clause. We keep it explicitly as in Note 11. A proof takes all three assumptions, then uses only unit propagation and binary splits on unset variables. A unit clause forces its sole remaining literal. An empty clause closes a leaf. An internal node requires both branches. Propagation costs zero splits. No clause learning, shared subtrees, extra derived clauses, XOR inference or arbitrary simplification is allowed. The choice of the next dial can depend on the branch and can even be made with unlimited computational help.

Let $d(F_C)$ be the minimum possible maximum number of splits down a root-to-leaf path in a refutation. Define

$$
D^*(n)=
\max_{F:\ T(F)\ne\varnothing}
\ \min_{\ell\in T(F)}
\ \max_{C\ni\neg\ell} d(F_C).
$$

An empty inner maximum is zero. The cost of checking that two starting values exist is separate. So are failed attempts, trials of other targets, and the cost of choosing pivots. This definition favors the prover. Even the most favorable eligible target and pivot choices face the lower bound.

**Theorem.** For $n\ge386$,

$$
\frac{n-4}{150}-1\ \le\ D^*(n)\ \le\ n-3.
$$

Moreover, for some such locks, every allowed proof for either genuine target needs at least $2^{(n-4)/150-1}$ conflict leaves. The upper bound is immediate since the three test assumptions fix different variables, and branching on every remaining variable suffices. Sections 2, 4 and 5 establish the lower bound.

For a fixed pivot rule and depth cap $d$, one test takes at most $2^{d+1}-1$ node visits and a full scan has at most $3m$ tests for $m$ clauses. Retrying at most two pivots per node costs at most $1+4+\cdots+4^d$ visits per test. Both searches are polynomial at logarithmic caps for the implemented polynomial-cost scorers. Neither is then complete. Existence of a short tree alone does not specify a fast algorithm for finding it.

## 2. An eligible family with exactly two genuine signed targets

Fix a cycle on $v=2k$ vertices. Add a perfect matching on those vertices. Call the resulting loop-free multigraph $G$. Edges with identical endpoints have distinct variables. For $k=1$ the cycle uses two distinct parallel edges. Open the closing cycle edge $e$ into two different terminal variables $s,t$. Each other edge gets one dial. Add a target dial $u$. At each vertex take the XOR of the three incident dials, using the appropriate terminal where $e$ was opened. Set the right side to one at the first vertex and zero everywhere else. Replace a parity equation by the four strict clauses forbidding its four wrong patterns. For example, to forbid 010 on $a,b,c$, use $(a\lor\neg b\lor c)$. Finally add

$$
(s\lor t\lor\neg u)\ \land\ (\neg s\lor\neg t\lor u).
$$

This gives $n=3k+2$ and $m=8k+2$. Sum all rows modulo two. Every internal variable occurs twice and cancels, leaving $s\oplus t=1$. Both guard clauses therefore hold for either $u$. Choose $s$, the $k$ matching variables and $u$ arbitrarily, then solve the path from left to right. It uniquely determines each remaining edge and $t$. This gives exactly $2^{k+2}$ keys.

Every edge of $G$ belongs to a cycle. Flip the variables on such a cycle, flipping both terminals if it uses $e$. This preserves all equations and the opposite ends. Thus every variable takes both values among working keys. Flipping any single variable other than $u$ breaks at least one equation. Consequently $T(F)=\{u,\neg u\}$.

The safety test for $u$ fixes $u=s=t=0$. The test for $\neg u$ fixes all three to one. In each case both guards disappear and the remaining parity graph $H=G-e$ is connected and has odd total right side. The original lock has many keys even though the restricted test has none.

### Parity after partial assignment

Delete an assigned edge and add its bit modulo two to each endpoint's right side. A connected component has a completion exactly if the XOR of its remaining right sides is zero. Necessity follows by summation. For sufficiency assign the non-tree edges arbitrarily and solve the spanning tree from its leaves. The last vertex works by even parity.

The clauses encode precisely the residual parity constraints. A row with at least two unknowns has no unit clause, one unknown is forced, and a row of degree zero conflicts exactly when its remaining right side is one. Thus forced moves peel leaves. Opposed units on the last edge can be serialized by taking one and then observing an empty clause at the other end. The argument counts each forced step at zero cost. No extra deductions arise from the guards under the test assumptions.

## 3. Exact chain formulas

Match consecutive cycle vertices in pairs. Each block has two parallel dials $x_i,y_i$ and adjacent connecting dials $z_{i-1},z_i$, with $z_0=s$ and $z_k=t$. Its two equations are

$$
z_{i-1}\oplus x_i\oplus y_i=[i=1],
\qquad x_i\oplus y_i\oplus z_i=0.
$$

The indicator is one only for the first block. More generally a segment is inconsistent precisely when its two endpoint bits XOR the sum of its charges to one.

**Note 11 score.** Let $B_i^\pm,T_i^\pm$ count open binary and ternary clauses using the two signs of dial $i$. The global policy maximizes

$$
(1+4B_i^+ +T_i^+)(1+4B_i^-+T_i^-).
$$

An intact parity row contributes two occurrences per sign. A row with an endpoint assigned leaves a binary parity constraint, one occurrence per sign weighted four. For a segment of length greater than one the two end pairs score 49, all interior variables 25. For one block the pair scores 81. Either child of an end split forces the other parallel bit and the next connector. This leaves a segment shorter by one with the same inconsistency, until the last split forces a conflict. Induction gives the exact depth $k=(n-2)/3$ and exactly $2^{k+1}-1$ nodes per completed target proof.

**Balanced proof.** Split the connector closest to the middle. The two child values put the inconsistency in opposite halves since their residual parities XOR to one and switching the connector toggles both. Keep a refutation of just the inconsistent half under each choice. The base block takes one split and two leaves. The recurrences for length $k>1$ are

$$
D(k)=1+\max(D(\lfloor k/2\rfloor),D(\lceil k/2\rceil)),\qquad
L(k)=L(\lfloor k/2\rfloor)+L(\lceil k/2\rceil).
$$

Thus $D(k)=1+\lceil\log_2 k\rceil$, $L(k)=2k$ and node count $2L(k)-1=4k-1$. Identifying a half by parity is only a way to choose subsequent pivots. Every leaf still passes ordinary unit propagation. The separate implementation in [separator.py](separator.py) uses only clause connectivity to seek a proof.

**Optimality.** For a connected odd component of cycle rank $r=|E|-|V|+1$, any permitted refutation needs at least $\max(1,2r)$ leaves. Additional even components cannot help. Fix a satisfying assignment to each and follow it when queried, pruning the other child. Argue by induction on remaining edges. Rank zero needs at least one leaf. Propagating a degree-one vertex clears it and preserves the rank of the remaining odd part. At a non-bridge split both children remain odd and connected with rank $r-1$, giving at least $2\max(1,2(r-1))\ge2r$ leaves. At a bridge split the ranks of the two pieces sum to $r$. Their parities differ, and the two values make opposite pieces odd. The bounds for the two odd children sum to at least $2r$. This completes the induction. Here $r=(3k-1)-2k+1=k$, so any binary tree has depth at least $\lceil\log_2(2k)\rceil$. Both minima are attained by the balanced construction.

## 4. A linear barrier independent of pivot choice

For a vertex set $A$, let $\delta_G(A)$ denote the multiset of edges of $G$ with exactly one endpoint in $A$. Choose $G$ as in section 2 satisfying

$$
v/4\le |A|\le v/2\quad\Longrightarrow\quad |\delta_G(A)|\ge v/50.
$$

Section 5 proves existence. Start from $H$ in either target test. Prune a proposed proof according to this strategy.

1. Maintain one active connected component of odd residual parity. Follow fixed satisfying assignments in all discarded components.
2. When a queried edge in the active component is a non-bridge, keep both branches. Both give a connected odd component. Increment the path counter $q$ on each. An edge like this cannot be forced by a degree-one vertex.
3. When the edge is a bridge, its removal splits the component. Exactly one of the two values makes the larger piece odd. Keep that answer, breaking ties between equal sizes arbitrarily. The other piece is even and can be answered consistently. A forced leaf move obeys the same strategy, retaining the other side. On the final two-vertex tree both sizes are equal and a forced move may immediately conflict.

A conflict on a retained path requires an isolated odd vertex, possibly reached during forced moves. Inspect the first stage at which the active set $A$ has size at most $v/2$. The previous active size exceeded $v/2$ and we kept at least half, so $|A|\ge v/4$. Include forced moves when counting the $b$ bridge removals from the active region up to this stage. Their discarded pieces and $A$ partition all original vertices.

Every discarded piece has at least two crossing edges in the original $G$ because its cycle spans every vertex. Every edge between final parts was removed before the parts separated or at that separation. These include at most $b$ active bridges, $q$ earlier active non-bridges and the single opened edge $e$. Moves in an already discarded part cannot cross this partition. Summing boundary sizes counts every crossing twice. Hence

$$
2b+|\delta_G(A)|\le 2(b+q+1),\qquad
q\ge |\delta_G(A)|/2-1\ge v/100-1.
$$

Every retained path contains at least that many genuine two-child nodes. Suppress unary nodes. A binary tree in which every leaf has depth at least $h$ has at least $2^h$ leaves, by induction. This explains the size lower bound separately from the depth lower bound. A single long path alone would not imply an exponential tree.

**Padding.** For any $n\ge386$ set $k=\lfloor(n-2)/3\rfloor$. This gives $v=2k\ge256$. Add zero, one or two fresh dials $w$, tying each to $s$ by the two binary clauses $(\neg w\lor s)$ and $(w\lor\neg s)$. Replace each binary clause $B$ by $(B\lor t)\land(B\lor\neg t)$ to retain strict triples. These dials vary with $s$ and cannot turn individually. Both safety tests force each $w$ by unit propagation and leave exactly the same parity test. Thus $v/100-1\ge(n-4)/150-1$ for every such $n$.

## 5. The balanced cut lemma

Fix a cycle of even length $v\ge256$ and choose a uniform perfect matching. Let $h(p)=-p\log_2 p-(1-p)\log_2(1-p)$. We use two elementary estimates

$$
\sum_{j\le pN}\binom Nj\le 2^{Nh(p)}\quad(0<p\le1/2),
\qquad
\binom Na\ge\frac{2^{Nh(a/N)}}{N+1}\quad(0<a<N).
$$

For the first estimate every bit string with at most $pN$ ones has Bernoulli-$p$ probability at least $2^{-Nh(p)}$. For the second choose $p=a/N$. The binomial mass at its integer mean $a$ is maximal by the ratio of consecutive terms, hence at least $1/(N+1)$. This proves both estimates with integer cutoffs rounded down.

If a set of size $a\in[v/4,v/2]$ has total boundary below $v/50$, its cycle and matching each contribute at most $v/50$. Cycle boundaries and the inclusion of the first vertex specify the entire set. Thus at most $2\cdot2^{vh(1/50)}$ sets are candidates.

For any fixed candidate of size $a$, symmetry under random permutations identifies the matching distribution with a fixed matching and a uniform $a$-subset. For $j$ split pairs, choose which $j$ pairs split, one endpoint per split pair and either both or neither from each remaining pair. Dropping the size constraint in the numerator gives the following upper bound on the probability of at most $v/50$ split pairs,

$$
\frac{\sum_{j\le v/50}\binom{v/2}{j}2^j 2^{v/2-j}}{\binom va}
\le(v+1)\,2^{(v/2)(1+h(1/25))-vh(1/4)}.
$$

The denominator estimate uses that $h$ increases up to $1/2$. A union bound over candidate sets yields at most $2(v+1)2^{-cv}$ for the probability of any bad cut, with

$$
c=h(1/4)-h(1/50)-\frac{1+h(1/25)}{2}>0.048.
$$

At 256 the bound is about 0.091. Its ratio between consecutive values of $v$ is $(v+2)2^{-c}/(v+1)<1$ thereafter. Some matching therefore works at every required size. The sample of shuffled graphs in the code checks the algebraic shortcut. It is not used as evidence of the cut lemma.

## 6. A sufficient condition for finding shallow proofs

Join two variables when they occur in the same open clause. Suppose every induced subgraph on $r>0$ variables has a set of at most $b$ vertices whose removal leaves components of size at most $\lfloor r/2\rfloor$. Deleting clauses or edges only makes the same separators more effective. For fixed $b$ try all sets of size at most $b$ and test connectivity.

Split on that set, skipping variables already fixed by propagation. In each branch, disconnected components can be solved independently. If the parent is unsatisfiable, every assignment to the separator has an unsatisfiable component or immediate conflict. A refutation of just that component is valid under the current assumptions. Trying the components until one fails avoids any assumption that the solver knows in advance which side is inconsistent.

With $D(0)=0$, depth is at most $b+D(\lfloor r/2\rfloor)$, hence at most $b\lceil\log_2(r+1)\rceil$. Per recursion level the sum of active component sizes grows by at most $2^b$, since each separator assignment partitions the other variables into disjoint sets. Even accounting for all trials of satisfiable components gives polynomial work at fixed $b$. This is a sufficient structural promise. It does not cover arbitrary inputs. The one-pivot experiment minimizes the largest piece even when a perfect half split is unavailable.

## 7. Why a stronger rule can escape the bound

Each complete four-clause parity group implies a linear equation over the field of two elements. Add these equations by symmetric difference, retaining the original clause IDs used for each row. A subset that reduces to a contradiction after assuming both supporting literals false proves the threatened clause safe. Gaussian elimination finds these consequences in polynomial time. Every graph construction here exposes $2k$ rows whose sum witnesses both safe turns, even after variable permutations and sign reversals.

The implementation reduces the two supporting variables to affine forms in the free bits. The two proposed values are inconsistent if an individual constant form disagrees, or the forms have identical linear parts but require opposite values of that part. All successes are rechecked from the clauses. Failure gives no conclusion about safety. No complete groups were found in the 600 random inputs. Even the single equation $x\oplus y\oplus z=0$ gives a solvable strict 3-CNF with no genuine one-dial repair. The above analysis does not give a general SAT decision algorithm.

See the [research references](README.md#research-background) for established proof-complexity, decomposition and XOR methods related to these arguments.
