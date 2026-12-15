# Note 16 • Proofs, assumptions and failure cases

These are direct arguments about the explicitly defined rules below. They are a research draft. The CNF homomorphism, variable elimination, graph minor and autarky concepts are established [1–4]. No claim of priority or general lower bound for SAT is intended.

## 1. What counts as a successful reduction

A strict instance is a finite set of clauses with three distinct variable IDs per clause. Opposite signs count as the same ID. The input may list duplicates. Normalize by sorting signed triples and taking a set. Let $N$ be the bit length of the ASCII DIMACS serialization before deduplication, including header and LF endings. Use dense labels on the occurring variables when discussing input complexity. The implementation can also process shorter clauses.

A **strict retraction** assigns every dial a signed literal on a retained variable, commutes with negation and fixes each retained variable positively. Every image clause, with all three variable IDs still distinct, must occur in the original formula. No substitution of constants, deletion of tautologies, subsumption or derived clause is allowed in this test. In symbols,

$$
\rho(\neg x)=\neg\rho(x),\qquad \rho^2=\rho,\qquad G=\rho(F)\subseteq F.
$$

An assignment satisfying $F$ satisfies $G$ on the retained variables. Conversely, from any assignment $b$ satisfying $G$ define $a(x)=b(\rho(x))$, evaluating signed literals in the usual way. For every clause $C$ we have $a(C)=b(\rho(C))=1$. Thus $F$ and $G$ are equisatisfiable, even on impossible inputs. This is the usual homomorphism argument [1]. It does not preserve the full solution set, the number of keys or all logical consequences. Composition of successive retractions onto nested retained sets is another retraction of the original clause set.

The **primal graph** has variables as vertices and edges between variables sharing a clause. At each elimination of $x$, join its surviving neighbors into a clique, remember their set $S$, and remove $x$. Always keep these structural edges even when the computed relation happens to be trivial. If $D$ is the conjunction of the current factors mentioning $x$, replace it by

$$
M(S)=D(0,S)\lor D(1,S).
$$

This is exact by existential quantification because all other factors are independent of $x$. Induct over the order. Retain the zero row for reconstruction and select one precisely when zero fails on a feasible setting. An all-zero outgoing table proves impossibility. The implementation stores the truth vector as bits of a Python integer. The verifier separately evaluates each entry with scalar Boolean assignments.

For an elimination order $\pi$ let $w(G,\pi)=\max |S|$. Define

$$
w_*(F)=\min_{\rho,\pi}w(\rho(F),\pi).
$$

The experiment asks whether $w_*(F)\le k$, where $k=\lfloor\log_2 N\rfloor$. An identity retraction is permitted. A fit requires a full structural order even when a shortcut could stop early on a contradiction. With a given order and map the time is at most $\mathrm{poly}(N)2^w$ since each local table has at most $2^{w+1}$ entries before projection. The factor of two is absorbed. The same bound applies to the particular polynomial proposal and greedy ordering used here at their achieved width. An optimum-order diagnostic can itself be exponential. A failed heuristic by itself supplies no lower bound.

## 2. A family with no forced pair and no nonconstant affine consequence

For $L\ge 7$ and $t\ge3$, make $L$ cyclic layers with $t$ cells of three bits each. There is a directed arrow $(i,h)\to(i+1,k)$ exactly when $h\ne k$, with layer arithmetic modulo $L$. This is the crown graph between each consecutive pair of layers. For each arrow $X\to Y$ and $j$ modulo three set $u=X_j$ and $(c,a,b)=(Y_j,Y_{j+1},Y_{j+2})$. Require

$$
\mathrm{NAE}(u,a,b)\ \land\ \mathrm{NAE}(\neg u,b,c),
\qquad \mathrm{NAE}(a,b,c)=(a\lor b\lor c)\land(\neg a\lor\neg b\lor\neg c).
$$

This gives $3Lt$ variables and $12Lt(t-1)$ distinct clauses. For a constant target the two demands conflict. If $a=b\ne c$ then $u=c$. If $b=c\ne a$ then also $u=c$. If $a=c\ne b$ then $u$ is free. Every nonconstant target has one free source position. The allowed pairs consist of a loop at every listed state plus a forward step around

$$
001\to011\to010\to110\to100\to101\to001 .
$$

The 64 possible pairs are recorded in [edges.csv](data/edges.csv).

**Single-bit witnesses.** Set all cells to the same one of the six patterns to obtain six keys. For any chosen dial select a step $s\to u$ in the displayed cycle changing its position. Put all cells one layer before it in state $s$ and all cells one layer after it in state $u$. In its layer every cell can independently choose $s$ or $u$. Complete the other $L-2$ transitions by five advances back to $s$ and $L-7$ stays. All arrows are legal. There are at least $2^t$ keys. Two keys can differ solely at the chosen dial.

For two different positions, the six uniform keys give all four pairs. For the same position in distinct cells, the single-bit witnesses give an unequal pair, and complementing the entire key gives the other unequal pair. Uniform keys give both equal settings. If an affine equation holds on every key, subtract the two single-bit witnesses over $\mathbb F_2$. The coefficient of that dial vanishes. Repeating for every dial leaves only the trivial equation. All arguments persist under a signed relabeling. This paragraph concerns the flexible construction only.

## 3. Why simple exact summaries fail

Any nonempty set $U$ of fewer than $Lt$ private variables misses at least one entire cell. The cell digraph is strongly connected. Between any prescribed columns one can choose a walk of any length at least two in a complete graph on $t\ge3$ columns, so one can reach the desired layer modulo $L$. Thus an arrow leaves a cell meeting $U$ for a completely untouched cell. For a removed source bit $u$, all four clauses in its two NAE conditions occur among the clauses incident to $U$.

Consider the relation obtained by existentially removing $U$ from just the incident clauses. Its projection onto the untouched target triple is exactly NAE. The four clauses forbid a constant triple. Six uniform keys witness the other triples. The target triple therefore obstructs each of these **separate** exact representation languages, even with extra existential variables.

* Binary clauses are closed under coordinatewise majority. If a majority falsifies a clause, at least two of three inputs falsify each of its at most two literals. Some input falsifies the whole clause.
* Affine equations over $\mathbb F_2$ are closed under ternary XOR by adding the three equations.
* Horn clauses are closed under coordinatewise AND. A violating meet has every antecedent true in both operands and its consequent false in at least one. A negative clause is the same argument with a false consequent. Renaming the variables allows a fixed choice of input polarities before taking the meet.

Closures survive conjunction and projection by combining witnesses coordinatewise. NAE contains 100, 010 and 001 but excludes their majority 000 and their XOR 111. After any sign flips the two forbidden strings remain complementary. One has at least two zeros. Change each of two zeros separately to a one. Both new strings are allowed but their meet is the forbidden string. These failures do not rule out mixtures of languages, alternative encodings, arbitrary circuits or existence-preserving rewrites.

The [census](data/relations.csv) checks all 256 ternary relations. Of them 166 pass majority, 52 pass ternary XOR, and 242 pass a meet orientation. These sets overlap. Twelve fail all three. Every relation was also compared to the intersection of the strongest binary constraints true of it. The NAE relation (mask 126) allows every pair, so the binary relaxation accepts all eight triples.

Each individual variable has $6(t-1)+2$ neighbors in the primal graph. Hence the initial boundary of any nonempty $U$ contains at least $6(t-1)+2-(|U|-1)$ dials. A Note 15 first step with at most two external neighbors would require $|U|\ge 6(t-1)+1$. No original dial has only two occurrences. For fixed $L$ and growing $t$ this exceeds any logarithmic private-group limit. No claim follows about an algorithm that first changes the formula.

### The quadratic information

In the Boolean ring $\mathbb F_2[x]/(x_i^2-x_i)$ define $q(a,b,c)=(1+a+b)(1+b+c)$. It is the all-equal indicator. Write $A=q(u,a,b)$ and $B=q(1+u,b,c)$. Using $q(u,a,b)=(1+u+b)(1+a+b)$ gives

$$
(1+b+c)A+(1+a+b)B=(1+a+b)(1+b+c)((1+u+b)+(u+b))=q(a,b,c).
$$

This also follows by resolving opposite pairs of clauses on $u$. It is a local consequence, not a new general decision procedure. [algebra.py](algebra.py) checks the sixteen rows and a single round using only complementary triple pairs with one opposite pivot and one shared signed literal. There were 21,056 new NAE pairs on the 672-dial example, including all 224 internal triples. No new pair appeared in the archive. This leaves other algebraic operations untested.

## 4. Discovery, simultaneous movement and the exact optimum on the rings

Count the number of **distinct unsigned triple supports** containing each pair of dials. A pair inside one cell has weight $2(t-1)$ because each predecessor supplies two different source positions. A pair across cells occurs in at most two supports. Connected components of the pairs of weight greater than two recover the cells. Every support has a singleton source cell and a doubleton target cell. Two sources share a successor exactly when they belong to the same layer, for distinct sources and $t\ge3$. This recovers directed cyclic order.

Keep one cell per layer on a directed closed walk of length $L$. A proper coloring of a cycle with three columns always exists. The code tries a starting cell and propagates reachable cells while retaining predecessor pointers, including a wrap-around check. For each discarded cell and its representative choose a common successor. Try the $3!\,2^3=48$ signed permutations of its coordinates against that successor. On a flexible arrow, for coordinate $j$ the two target pairs intersect exactly at $j+2$. This identifies the coordinate, and the signs with fixed target literals then uniquely identify the source sign. The same support argument works on rigid arrows, with a uniquely oriented first NAE pair. Thus the original position-wise map in hidden coordinates is recovered. The recognized ring reduces to $3L$ dials and $12L$ clauses. Every edge maps to a real edge. A final clause test makes failed recognition harmless on arbitrary inputs. All stages take polynomial time.

**Optimality for the flexible construction under the stated rule.** Two adjacent cells form a six-vertex clique. Any permitted map must be injective on those six variables. The target has no six-cliques other than a pair of adjacent cells, since the cell graph has no triangle and each cell holds only three variables. The six unsigned supports on that source arrow map bijectively onto the six supports of the target arrow. Within those supports each source variable occurs twice and each target variable four times. Thus the entire source cell maps to a source cell and the target to a target cell, with orientation preserved. Overlapping arrows give a well-defined map on cells.

One directed length-$L$ cycle must map to a directed length-$L$ cycle meeting every layer. Its image has at least $3L$ variables, $12L$ clauses and a subgraph of minimum degree eight. No permitted map and order can do better on width. Our retained cycle attains this bound. Eliminate any one cell consecutively, connecting its two neighbors, then repeat on the shorter cycle. The degrees as that cell disappears are 8, 7 and 6 until the final nine-vertex clique. A minimum-degree choice always finishes the partially removed cell before starting a new one. Therefore $w_*=8$.

If all cells in one layer are fixed pointwise, a source directly before that layer must keep its original column. Its outgoing arrows to all but one fixed column uniquely determine the missing column. The support and sign argument fixes its bits too. Iterating around the ring forces identity. For an idempotent map, if no cell of a layer moves to another cell, the map is injective on that layer and fixes each dial. Consequently every proper retraction must move at least one cell in every layer, changing at least $3L$ dial images at once. At fixed $t$ this is linear in the input variable count. The explicit 84-dial check rejects 36,288 candidate single-cell moves.

**Control locks.** A rigid edge keeps the twelve clauses and adds $(u\lor\neg c\lor b)$ and $(\neg u\lor c\lor\neg b)$ per position. Together with the second NAE pair, these imply $u=c$. A flipped edge replaces the source by its complement throughout. The all-equal layout admits six constant keys. An entire flipped return layer gives an impossible complement around a closed path. A single flipped edge is also impossible because its endpoints are linked by an all-equality path through the other layers. The proposed retraction was rejected for all eleven single-defect presentations. Rejection alone is never the reason for the UNSAT label.

## 5. Certifying the exact threshold on 2,160 archived formulas

The benchmark was fixed before this study. The audit concerns $w_*\le\lfloor\log_2N\rfloor$ on each particular input. A high lower bound for one cap says nothing about larger fixed constants in a logarithmic cap.

**Strict-map certificate.** Make one target domain for each *signed literal*, with the domain of a negation always the complement of the positive literal's domain. Start with all signed variables, excluding a dial's own negation and both signs of every variable sharing a clause with it. These exclusions are sound because image variables must be fixed and a strict clause cannot receive two copies of one variable. If signed literals $a,b$ co-occur, their images must co-occur with exactly those resulting signs. Intersect the domain of $b$ with the union of the signed neighborhoods of the candidates for $a$. Propagate until stable. The identity always survives.

To test a remaining value $a\mapsto v$, temporarily fix it and fix the underlying target variable positively. An empty domain proves that particular candidate impossible. Remove only failed values, then propagate again. This is a necessary-condition test. It may be inconclusive. If only one variable remains undetermined, test every possible signed image against every clause it affects. Two SATLIB inputs required this last step. All 2,068 blocked inputs were certified to have only identity. [rigid.py](rigid.py) uses bit masks, and [verify_rigid.py](verify_rigid.py) replays the failed candidates using sets and a separate propagation implementation. In logs, a root is zero-based and bits $2i,2i+1$ represent the positive and negative literals on variable $i+1$.

**Width certificate.** An elimination of width $k$ supplies a tree decomposition of width at most $k$. Use one bag consisting of a removed vertex plus its remaining neighbors. Attach it to the bag of the first later neighbor when one exists. Fill makes the other neighbors appear in that parent. Following parent pointers gives connected occurrences of each vertex. Join the component trees arbitrarily. Edge deletion and vertex deletion cannot increase width. Contracting adjacent vertices replaces both names by one in all bags. Their occurrence subtrees touch because some bag contains the edge. Finally, a nonempty graph with bags of size at most $k+1$ has a vertex of degree at most $k$. Remove redundant leaf bags contained in their parents. A variable unique to a remaining leaf has all its neighbors in that leaf, and a single bag is immediate. Consequently the minimum degree of any nonempty minor lower-bounds every order's width [3].

For 2,060 formulas a sequence of edge contractions (with optional deletion of isolated vertices) gives a minor above the cap. The check rebuilds the minor from the original edges and branch sets. For the remaining eight exclusions, no width-$k$ order exists by complete prefix exploration. The graph after deleting a set $U$ has an edge between two survivors exactly when the original graph has a path between them with internal vertices in $U$. This follows by induction on elimination. Thus the set of surviving vertices is sufficient for memoization. Expand every removal with at most $k$ neighbors, accepting a suffix with at most $k+1$ vertices. [exact.py](exact.py) carries forward filled edges. [classify.py](classify.py) recomputes each reachable graph via the connected components of deleted vertices. The eight negative width tests reached 20,419 distinct prefix sets summed over the eight graphs. This diagnostic is exponential in the worst case.

| Stage | New fits | New exclusions | Still unclassified |
| --- | ---: | ---: | ---: |
| Greedy order plus first minor and map tests | 81 | 2,046 | 33 |
| Alternative orders and contraction sequences | 10 | 14 | 9 |
| Exhaustive prefix diagnostic | 1 | 8 | 0 |
| Total | 92 | 2,068 | 0 |

No strict reduction was used for an archive fit. The 92 successful orders were replayed against explicit tables. They give 50 SAT and 42 UNSAT results. The excluded cases have 1,045 SAT and 1,023 UNSAT labels. Thus none of the exclusions is a SAT decision. On the 2,000 SATLIB formulas all lower bounds are between 20 and 22 inclusive, while every cap is 14. These finite data alone cannot exclude a larger constant $c$.

## 6. Partial keys and an infinite obstruction

A nonempty **autarky** satisfies every clause it touches. Ignore unused variables. Deleting the touched clauses preserves satisfiability. A key of the remaining formula can be combined with the partial assignment since the rest contains none of its variables. Even an impossible formula can admit such an assignment on a dispensable part. Conversely, any minimally unsatisfiable formula without unused variables admits no nonempty autarky. Otherwise a proper subset of its clauses would still be unsatisfiable.

**Discovery up to size $k$.** Start with each signed literal in turn. If a touched clause lacks a true literal, one of its unassigned literals must become true in any successful extension. There are at most two choices. Recurse on all such choices until success, failure or the size limit. Prune if a set of pending clauses has pairwise disjoint remaining supports and exceeds the number of further assignments allowed. Every successful extension must use one new dial in each of those disjoint supports. This proves completeness up to size $k$ and the bound $\mathrm{poly}(N)2^k$. Repeating after deletion costs at most another polynomial factor. The assignment size is measured in dials, not clauses or bits of a rule description.

**Archive follow-up.** Freeze $k$ at the original bit-length threshold. Repeatedly take the first autarky found until none remains. The final residual is independent of the choice of feasible small autarkies. If assignments $A,B$ are both available, after applying $A$ the remaining clauses contain no variable of $A$. Restricting $B$ to still-used, still-unassigned variables is a valid autarky there whenever it touches anything. This removes exactly the remaining clauses touched by $B$. Reversing the roles yields the same joint deletion. Termination and this diamond property imply a unique irreducible clause set. This reasoning is specific to deletion with a fixed cap.

Of 2,068 exclusions, 1,823 admitted no such first step. In the other 245 the chosen sequence removed clauses. After dropping unused variables, a fresh map check and minor certificate rule out a fit in every residual. This applies to the tested pipeline of peeling to exhaustion before strict retraction and full-table elimination. It is not a theorem about arbitrary interleaving or other preprocessors.

**Two-guard example.** Add $z,w$ to a strict formula $H$ on $n\ge3$ original dials. For each $i<j$ add $(x_i\lor x_j\lor z)$ and $(\neg x_i\lor\neg x_j\lor w)$. For each $i$ add $(x_i\lor\neg z\lor w)$ and $(\neg x_i\lor z\lor\neg w)$. The graph is complete, every dial occurs with both polarities and no strict nonidentity retraction is possible. The first table needs $n+1$ neighbors. Nevertheless $z=w=1$ alone satisfies all new clauses. Both scrambled controls in [padding.csv](data/padding.csv) returned the original clause set size after the size-two search.

### Exact half-size family

For arbitrary strict $H(x_1,\ldots,x_n)$ add $n$ guards $z_i$. For every ordered pair $i\ne j$ add

$$
(x_i\lor x_j\lor z_j)
\land(\neg x_i\lor\neg x_j\lor z_j)
\land(\neg z_i\lor z_j\lor x_j).
$$

Call the result $P(H)$ and let $\alpha$ be the minimum size of a nonempty autarky on a formula with one. Then

$$
\alpha(P(H))=n,\qquad w_*(P(H))=2n-1,\qquad P(H)\text{ is SAT}\iff H\text{ is SAT}.
$$

*Proof.* If fewer than $n$ variables are set, some pair $x_j,z_j$ is untouched. Assigning any $x_i$ leaves one of the first two clauses into that pair touched and unsatisfied. Thus all $x$ variables are unset. Assigning $z_i=0$ fails a first clause ending at $i$, and assigning $z_i=1$ fails the last clause into the untouched pair. No nonempty assignment of fewer than $n$ variables works. All $n$ guards set to one satisfy all the added clauses, proving both the upper bound and equivalence. Every pair of variables co-occurs, so the primal graph is complete on $2n$ vertices. A strict retraction cannot identify adjacent variables. The identity is the only retraction and the width is exactly $2n-1$.

For a sparse starting sequence $N=\Theta(n^2\log n)$. Both $n$ and $2n-1$ eventually exceed $c\log_2 N$ for any fixed $c$. This blocks a universal logarithmic guarantee for bounded autarky peeling, strict retractions and explicit full-table elimination under these rules. It supplies no lower bound for other SAT methods.

**Polynomial discovery despite linear assignment size.** Count distinct unsigned supports. The pair $(x_j,z_j)$ occurs together in exactly $2(n-1)$ supports, one with $x_i$ and one with $z_i$ for every $i\ne j$. A different pair of original variables can appear with at most $n-2$ other original variables plus two guards. Any other pair occurs in at most two supports. Since $n\ge3$, the maximum-weight pairs recover the hidden matching. Within each pair, count appearances as the singleton beside another complete matched pair. An original variable has $2(n-1)$ clauses of that kind. A guard has $n-1$, all with the same sign. Set each guard to make that singleton literal false. In the original coordinates this sets every guard to one. Verify every touched clause explicitly. This works after arbitrary consistent sign flips and relabelings. It takes polynomial time and recovers precisely the original residual formula, up to its hidden signs and names.

[guards.py](guards.py) tested 24 source formulas, the first four per family and SAT status in archive order, each with two signed permutations. All 48 recoveries matched the transformed source clause multiset exactly. This test concerns structured padding. The source $H$ is unrestricted, so the detector has no guaranteed further move.

## 7. What would be sufficient

A polynomially discoverable, sound process that guarantees on **all** strict 3-SAT inputs either a correct decision or a residual with a verified order of width at most $c\log_2 N$ would give polynomial-time 3-SAT if the whole preprocessing, reconstruction and residual sizes were polynomially bounded. In particular a branching reduction must bound all branches together. The methods above fail this guarantee. A logarithmic-width reduction is sufficient, not necessary, for polynomial-time SAT. Failing to find one is no argument for either answer to P versus NP.

A next controlled question is whether transformations that use derived clauses or permit tautological image clauses can shrink the certified rigid examples. The map proofs here rely on strict image membership and cannot establish failure of those broader methods. Any replacement rule must supply a sound witness transformation or an independent proof of equisatisfiability.

## Sources and related work

1. Stefan Szeider, [Homomorphisms of Conjunctive Normal Forms](https://ac.tuwien.ac.at/files/pub/szeider-2003.pdf). Complement-preserving maps, retractions and satisfiability equivalence.
2. Rina Dechter, [Bucket Elimination](https://ics.uci.edu/~dechter/publications/r48b.pdf). Exact elimination and exponential dependence on induced width.
3. Vibhav Gogate and Rina Dechter, [A Complete Anytime Algorithm for Treewidth](https://arxiv.org/abs/1207.4109). Minor-min-width and exact search.
4. Szeider, reference 1, on the connection with autark assignments. The guard and ring constructions in this draft are worked examples for specific LockLab rules.
5. Stephen Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf). The complexity question.
6. [SATLIB benchmark collection](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) and the [pinned LockLab benchmark](https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/benchmarks).
