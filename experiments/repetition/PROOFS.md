# When one small lock appears a thousand times

**Boolean Lock Lab · Research note 15 · 15 December 2026**

[Illustrated paper](../../papers/LockLab-Repeated-Subproblems.pdf) · [Experiment guide](README.md)

The question in Note 14 was whether repeated work can be recognized even on formulas with no useful affine or quadratic equation that holds on every solution. This note gives a positive answer for one class, an exact test of membership for a related structural parameter, and a limitation for arbitrary 3-SAT. This is a research draft prepared with ChatGPT for independent review. No priority claim is made.

## 1. Why the old example is a useful test

Write $F$ for a CNF formula of encoded length $N$ bits. The input uses three or fewer distinct variables per clause, consecutively numbered active variables and no hidden metadata. A signed relabeling permutes variables and can complement each variable consistently in all clauses. It can also reorder clauses and literals. It preserves satisfiability and has an inverse on assignments.

Start with a nonempty strict 3-CNF $H$ on $p$ used variables and $m$ clauses. For $b\ge1$ use selector dials $s_1,\dots,s_b$ and $t_1,\dots,t_b$. Each cell $(i,j)$ has four private copies of $H$ labeled $(a,d)\in\{0,1\}^2$. In each copy, set $g=s_i\oplus a$ and $h=t_j\oplus d$, two signed literals that are true on a mismatch. For each copied clause $P\lor Q\lor R$ use two fresh dials and three clauses

$$
(g\lor P\lor u)\land(\neg u\lor Q\lor v)\land(\neg v\lor R\lor h).
$$

Eliminating $u,v$ leaves $g\lor h\lor P\lor Q\lor R$. If all five literals are false the clauses force $u=v=1$ and then fail. If $g$ or $P$ holds choose $00$, if $h$ or $R$ holds choose $11$, and if $Q$ holds choose $10$. Exactly one copy per cell must solve its source. In the homogeneous family $G_b(H)$ all copies use the same source, so the grid and $H$ are equisatisfiable. The dimensions are

$$
V=2b+4b^2(p+2m),\qquad M=12mb^2.
$$

For clarity, the solvable homogeneous grid also has the following property from Note 14. For each pair of different dials there is a single assignment to the other dials under which all four pair settings work. Here is a short proof. Fill unaffected copies with a source key. Their helpers can be fixed independently of the guards. For two selector axes this suffices. For one private axis and one selector axis, use the opposite bank to keep a guard true in the affected copy. For two private axes of the same corner label, keep both guards true there by using the complementary label throughout the grid. For different labels, choose a third label throughout so that each affected copy has a fixed true guard. A gadget with no free helper can then ignore its data. If a helper is free, keep both ends true by the guards or set the unguarded end literal true. In the latter case the only private axis in that copy is the helper. For a free $u$ set $v=1$, for a free $v$ set $u=0$, and if both are free set $Q$ true. This gives a common background for each pair.

For any multilinear polynomial of degree at most two over the binary field that vanishes on all keys, XOR its values around this square. Only the coefficient of that pair's product survives, so it is zero. Adjacent differences and one evaluation eliminate the linear and constant terms too. After $x^2=x$, no nonzero degree-at-most-two identity on the original variables holds on all keys. One middle clause per copy gives $4b^2$ disjoint triples. Thus Note 14's minimum affine cover rank on the original clauses satisfies $\kappa\ge4b^2$ even with every valid affine consequence. This argument applies on the solvable side. No assumption about equations true on an empty solution set is needed.

## 2. Discovering the hidden clauses without their labels

Take every variable with exactly two occurrences of opposite polarity in the raw input. Each such variable becomes an edge between its two clause occurrences. Parallel edges are allowed. For an assignment orient each edge toward the clause that its literal satisfies. A vertex can also be satisfied by an external literal. Process all edges selected from the original occurrence counts in **one simultaneous pass**. This is a form of existential variable elimination [1,2].

**Lemma 1.** A tree component projects to the disjunction of all its external literals. A component with a cycle projects to true.

*Proof.* A tree with $q$ vertices has $q-1$ edges. At least one vertex must be satisfied externally. Given such a vertex, orient edges away from that root to satisfy every other vertex. If the component contains a cycle, choose a spanning tree and a spare edge. Use the spare edge to satisfy its endpoint and orient the tree away from there. This works for a parallel pair as well. An isolated clause projects to itself. An empty disjunction means false, and a disjunction containing both signs of a variable means true. Different components have disjoint eliminated variables, so the projections compose even with shared external variables. Save the trees to reconstruct keys. ∎

One must include *all* variables meeting the count, even if some used to be source data. No guess about which dials are helpers is justified. In a grid every helper qualifies. For every selector the raw occurrence count is $4bm$, while a private data dial occurs at most $m$ times and a helper twice. Thus the set of raw maximum-frequency vertices recovers the selectors after any signed relabeling. The count suggests a batch only. The code checks every actual boundary. The complete planner also works when the frequency test finds nothing useful.

Contracting the two helper edges of each gadget conceptually turns its clause path into one vertex bearing both guards and the data literals. Any additional eligible edges are exactly the opposite-polarity two-occurrence data dials in that private copy. Contracting a path preserves whether the component is a tree or has a cycle. Every surviving projected row therefore consists of both guards and the corresponding one-pass projection of $H$, with repetitions removed. This description holds even if the source becomes disconnected or empty.

## 3. Exact summaries and the cost of repeated work

Use a graph with one vertex per remaining variable. Join variables that occur in a common projected clause, including binary ones. A **block** $U$ is a nonempty connected set with external neighborhood $S=N_G(U)$ of size at most two. Take the conjunction $D$ of all current clauses touching $U$. All its variables are in $U\cup S$. Replace it with the relation

$$
R(s)=1\quad\Longleftrightarrow\quad
\exists u\in\{0,1\}^{|U|}\ D(u,s)=1.
$$

For each false row $s$ add the single clause

$$
\bigvee_{i\in S}(x_i\ne s_i).
$$

This is a clause of width at most two. With no boundary, a failing row is the empty clause. Save one witness per true row. The rest $E$ of the formula contains no $U$, so $\exists U\,(D\land E)\equiv R\land E$. In reverse order any key of the final formula selects a saved local witness at every step. After Lemma 1, check all original clauses directly. A failed final 2-SAT check is a proof of impossibility [3]. When the algorithm cannot find a full structural plan within its cap, it returns `OUTSIDE` and makes no SAT decision.

**Verified reuse.** Restrict a block to a row of its boundary table, remove satisfied clauses and false literals, and normalize duplicates. An empty set of clauses succeeds without search, and an empty clause fails immediately. On other rows the program proposes earlier formulas with equal size, clause-length and unsigned per-variable polarity-count signatures. A proposal is accepted only after a signed bijection $\pi$ is found and checked on every literal of every clause, with $\pi(\neg x)=\neg\pi(x)$ and $\pi(F_1)=F_2$ as clause sets. The induced invertible assignment map preserves both answers. Positive witnesses are transferred and rechecked. This is related to symmetric component caching for model counting [4].

The matcher jointly refines literal colors by opposite signs and incident clause colors. It tries to individualize ambiguous colors with a fixed limit of 64 refinement states per comparison and tests up to 12 recent templates in a matching bucket. A collision, budget exhaustion or unrecognized isomorphism leads to fresh work. No polynomial-time guarantee for arbitrary signed isomorphism discovery is assumed. The two source formulas in `examples/seven-*.cnf` have identical supports and signed counts and opposite answers. Counts alone would be unsafe.

## 4. An exact polynomial-time test for the block limit

**Definition.** Start with the projected graph of Section 3. Mark the clauses of length at least three. Each move removes a connected block $U$ with at most two external neighbors. Join those neighbors by an edge when there are two, **even if its actual summary is true**. Drop marks hit by the move. Stop successfully when no marks remain. The final unmarked graph may be arbitrarily large. Define

$$
\lambda(F)=\min_{\text{successful plans}}\ \max_j |U_j|.
$$

Take the empty maximum to be zero. The input to this definition includes the fixed pass of Lemma 1. This is an optimum within these rules. Semantic simplifications, extra eliminations and alternative clause encodings can change it. Virtual fill makes the graph a conservative representation. The final Boolean formula uses only real clauses.

**Lemma 2 (exchange).** If $A,B$ are legal moves in the same graph, then after removing $A$, the set $B\setminus A$ is either empty or a legal move no larger than $B$. The analogous statement holds with $A,B$ exchanged. Both two-step orders leave the same graph.

*Proof.* Removing $A$ preserves adjacency outside $A$ and connects exactly the endpoints of paths through $A$. Thus the surviving portion of connected $B$ stays connected. A possible new external neighbor of $B\setminus A$ requires a fill edge with one endpoint inside and one outside. There is at most one such new external neighbor since $|N(A)|\le2$.

If $A\subseteq B$ then any outside endpoint was already a neighbor of $B$. Otherwise, if a fill edge reaches $B\setminus A$, some vertex of $A\setminus B$ was an old external neighbor of $B$. For disjoint sets this follows from the original edge into $A$. For overlapping sets follow a path in connected $A$ out of $B$. That neighbor has disappeared. The boundary size cannot increase. After removing the union, two surviving vertices are adjacent exactly when connected originally by a path whose internal vertices lie in the union. This condition is independent of the order [5]. A marked clause survives exactly when it misses the union. ∎

**Theorem 1.** For each integer $k\ge0$, greedy removal of any available block of size at most $k$ succeeds exactly when $\lambda(F)\le k$. Both the threshold test and the optimum can be computed in polynomial time.

*Proof.* Suppose a successful sequence exists and choose any legal first move $A$ under that cap. Commute it through the sequence using Lemma 2. At each step the remainder of $A$ is legal or empty, and so is the remainder of the next scheduled move. Skip empty remainders. This constructs a successful continuation respecting $k$. The surviving marks can only decrease. Induction proves the assertion, since every move removes at least one vertex.

For discovery, enumerate every set $S$ of at most two vertices and compute the connected components of $G-S$. A connected legal $U$ is exactly such a component for $S=N_G(U)$. Conversely every such component has boundary contained in $S$. At most $v$ rounds on a projected graph of $v$ vertices and at most $e_{\max}$ edges need $O(v^3(v+e_{\max}))$ elementary graph work, plus polynomial bookkeeping. Binary search on $k$ gives the optimum. Equivalently take a smallest legal move each time and record the largest one used. If a plan fits the optimum limit, such a smallest move always fits and leaves a feasible continuation. ∎

`blocks.py` uses a different complete implementation of the threshold test. From each seed, grow a connected set, assigning a selected frontier vertex either to the set or to the boundary. A legal solution containing the seed determines a surviving path. If the frontier plus declared neighbors already fits two, stop. If their total exceeds remaining private slots plus two, prune. No selected internal vertex can have degree above $k+1$. Each path has at most $k-1$ inclusions and two exclusions, so there are polynomially many prefix histories. The optional batch by maximum raw frequency is safe by Lemma 2. `archive.py` independently enumerates all cuts of sizes zero to two via bit masks and uses smallest moves.

**Corollary.** If $v$ vertices remain after projection and the structural plan uses $q\le v$ blocks of sizes at most $k$, the local enumeration count before early exits or reuse is at most

$$
\sum_{j=1}^q 2^{|S_j|+|U_j|}\le4q\,2^k.
$$

The plan, bounded matcher, reconstruction, and final implication-graph test have polynomial cost apart from those local enumerations. Computing the optimum first and using its plan gives $T(N)\le\mathrm{poly}(N)2^{\lambda(F)}$. For the implemented capped solver the exponent is bounded by its chosen cap on accepted inputs. With $k=\lfloor c\log_2 N\rfloor$ and fixed $c$, discovery, every accepted decision, and every refusal are polynomial-time. A refusal does not decide the problem.

## 5. The precise separation on scrambled grids

Let $H'$ be the one-pass projection of $H$ by Lemma 1. Let $d$ be the size of its largest connected component of active data variables in the clause graph on variables, counting zero if there are none.

**Theorem 2.** For every signed permutation and clause/literal reordering of the homogeneous grid,

$$
\boxed{\lambda(G_b(H))=d\le p.}
$$

*Upper bound.* By Lemma 1, after projection the private components are copies of components of $H'$. Each touches at most its own pair of selectors. Removing them leaves only binary or shorter clauses on selectors. Clause components that projected to true require no work.

*Lower bound.* Fix a largest surviving private component $C$ of size $d>0$ and its two selectors. Every vertex of $C$ touches both selectors, and these selectors are adjacent. Consider the first move intersecting $C$ or its selectors. Such a move is necessary because an original wide clause involving $C$ would otherwise survive. If it takes a selector, every untouched vertex of the $d+2$ set is a neighbor, so the move must take at least $d$ vertices. If it takes only part of $C$ and no selector, connectedness supplies a third neighbor besides the selectors. This is illegal. If $d=0$ there are no wide clauses. ∎

For either seven-dial, 30-clause source used here, all dials survive and their graph is complete. Thus $\lambda=7$ independent of the grid side $b$. On the solvable family, $\kappa\ge4b^2$ by Section 1. The two parameters count different operations. The separation proves a limitation of the earlier rule and shows how to bypass that limitation. It supplies no general SAT lower bound. It also illustrates why one need not enjoy a small balanced separator of the entire formula to benefit from repeatedly eliminating pieces with small external neighborhoods.

## 6. A barrier at three shared variables

Even an unlimited supply of exact matches does not settle arbitrary formulas. For each original clause $a\lor b\lor c$ introduce a fresh private bit $z$ and replace the clause by

$$
(a\lor b\lor z)\land(\neg z\lor b\lor c).
$$

Setting $z=0$ or $1$ shows that existentially eliminating it gives the original clause. Equivalently, both clauses fail to have a simultaneous completion only when $a,b,c$ are all false. Each individual gadget is a copy of the same one-bit problem with three external dials. A single table solves every gadget, yet composing those tables reproduces arbitrary 3-SAT [6]. A real algorithm could itself apply more transformations to that output.

There is a direct reason this table cannot always be recorded by 2-CNF. Satisfying assignments of every binary clause are closed under coordinatewise majority of three assignments. If both literals were false in the majority, at least two of the three inputs would falsify each literal, with at least one input falsifying both. Conjunction and existential projection preserve this closure. The relation $a\lor b\lor c$ includes $100,010,001$ but excludes their majority $000$. Thus even auxiliary existential bits in 2-CNF cannot encode its exact feasible boundary rows.

Separately, the conjunction of every positive triple on $n\ge3$ dials has a complete graph, no eligible opposite-sign contractions and $\lambda=n-2$. Every first move leaves at most two vertices. The all-ones key is obvious. This is a lower bound on the chosen method even for easy inputs.

**Next test.** For wider boundaries of manageable size, collect every unary and binary clause true on the feasible rows and compare the resulting 2-CNF table with the whole relation. Equality makes replacement safe. A surviving extra row is an explicit obstruction to that representation. Finding a sequence of such semantic rewrites needs its own discovery bound. Lemma 2 uses the two-neighbor condition.

## Literature and scope

These proofs stand on their own. Existing work motivates the elimination, decomposition and reuse techniques. This study uses an explicit graph rule, cap and solver. It makes no claim that those areas began here.

1. Oliver Kullmann and Xishun Zhao, [On Davis–Putnam reductions for minimally unsatisfiable clause-sets](https://arxiv.org/abs/1202.2600). Context for singular variable eliminations.
2. Rina Dechter, [Bucket elimination. A unifying framework for reasoning](https://ics.uci.edu/~dechter/publications/r48b.pdf). Local variable elimination and messages.
3. Bengt Aspvall, Michael Plass and Robert Tarjan, [A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf). Implication graphs and 2-SAT.
4. Timothy van Bremen, Vincent Derkinderen, Shubham Sharma, Subhajit Roy and Kuldeep Meel, [Symmetric Component Caching for Model Counting on Combinatorial Instances](https://www.cs.toronto.edu/~meel/Papers/aaai21-bdsrm.pdf). Earlier reuse of symmetric subproblems in model counting.
5. Donald Rose, Robert Tarjan and George Lueker, [Algorithmic Aspects of Vertex Elimination on Graphs](https://epubs.siam.org/doi/10.1137/0205021). Elimination graphs and fill.
6. Stephen Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf). Complexity and reductions.
7. Robert Ganian, M. S. Ramanujan and Stefan Szeider, [Combining Treewidth and Backdoors for CSP](https://arxiv.org/abs/1610.03298). Related structural approaches using torsos and tractable residual problems.
