# Note 14 · How many bits must we branch on?

This is an exploratory argument for Boolean Lock Lab, prepared with ChatGPT. The proofs below specify exactly which reductions they cover. No claim of priority or resolution of P versus NP is made. [Reproduction guide](README.md) · [Previous note](https://github.com/helenristov/pnp-lab/blob/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/papers/LockLab-Unified.pdf)

## 1. What would be enough?

Let $N$ be the explicit bit length of a 3-CNF instance $F$. We measure active variables, dropping unused names and renumbering if needed. Suppose a uniform deterministic algorithm computes a representation $D$ and a length $r$ in polynomial time. A uniform polynomial-time checker accepts a bit string $z$ of length $r$ exactly when its test succeeds. For decision we need

$$
\mathrm{SAT}(F)\ \Longleftrightarrow\
\exists z\in\{0,1\}^r\ \mathrm{Check}(D,z)=1.
$$

A search algorithm should also reconstruct a key, or use the decision method on successive restrictions. With polynomial costs $p$ for discovery and $q$ per string, including reconstruction, the worst-case time satisfies

$$
T(N)\le p(N)+2^r q(N).
$$

If $r\le c\log_2 N$ for one fixed $c$ on **every** input, the right side is at most $p(N)+N^c q(N)$. This includes rejection on impossible inputs. A fixed number of calls to a hidden SAT oracle would not qualify as polynomial work.

**Converse.** If P = NP, a polynomial-time SAT decision algorithm exists. A reduction can run it and emit a constant yes/no result with $r=0$. If a key is needed, try a zero on the next dial and call the decider on that restriction. Keep zero if possible and one otherwise. At most $n$ restrictions recover a key on a solvable lock. Widths below three can be kept or padded. Thus the unrestricted existence claim is equivalent to P = NP. This uses the standard NP-completeness of 3-SAT [1].

**Counting solutions is a different requirement.** If every old solution must be the unique decoded output of some string, then $2^r$ must be at least the number of keys. A conjunction of $m$ disjoint positive triples has $7^m$ keys, so such an encoding needs $r\ge m\log_2 7$ even though one key is immediate. The method below retains all original clauses and can return one completion for each successful trial. It need not list every completion.

## 2. A polynomial-time way to choose the bits

All triples below are clauses on three distinct variables. A formula may also contain shorter clauses. A **cover** is a set of variables hitting every triple. After fixing a cover, delete satisfied clauses and false literals. Every residual clause has length at most two, so a deterministic 2-SAT algorithm finishes the decision in polynomial time [2]. A cover is a strong backdoor into 2-CNF in the sense of [3]. We count its independent bits using binary linear algebra. This is related to the rank objective for graph vertex cover [4].

### Extract only necessary equations

A clause on a triple excludes one truth pattern. If the excluded patterns include all four of one parity, every key must have the other parity. For each exact padded pair $(a\lor b\lor p),(a\lor b\lor\neg p)$, derive the binary clause $(a\lor b)$. Combine $(a\lor b)$ and $(\neg a\lor\neg b)$ to infer that the signed literals disagree. Include input units and detect empty clauses. These are the only extraction rules used in `choices.py`. They run once on the input, without recursive inference. Other sound polynomial extractors can be substituted in the theorem.

Let $Ax=b$ be the resulting necessary system over $\mathbb F_2$. Inconsistency certifies UNSAT. Otherwise row reduction writes every solution of the system as

$$
x_i=d_i\oplus\langle v_i,z\rangle,
\qquad z\in\mathbb F_2^{n-\mathrm{rank}(A)}.
$$

Here $d_i$ is a constant and $v_i$ a vector of coefficients. The code uses sparse bit positions of the free variables, an equivalent coordinate system. Every key is represented. Some represented assignments may violate other clauses.

### Project a cover

For a cover $B$, let $W=\mathrm{span}\{v_i:i\in B\}$ and $r=\dim W$. The projected assignments of the linear system on the cover have exactly $2^r$ possible values. To generate them, take a basis $w_1,\ldots,w_r$ of $W$ and branch on the $r$ inner products $\langle w_j,z\rangle$. Independent rows give a surjection onto $\mathbb F_2^r$. These bits fix every variable with $v_i\in W$, including all those in $B$. Offsets are added back when computing literal values.

For each trial restrict the **original** formula, solve its 2-CNF remainder and check the returned key. A working key survives its own projection. Every accepted completion satisfies every original clause. If all trials fail there is no key. Keeping the original clauses matters because dropping the clauses that gave the equations could leave an incompatible binary completion. No algorithm for arbitrary mixed XOR and 2-CNF is assumed.

### Theorem 1 · Discovering a cover within a factor of three in rank

For the chosen necessary system define

$$
\kappa(F,A)=\min_{B\text{ hits every triple}}\dim\mathrm{span}\{v_i:i\in B\}.
$$

Start with the zero subspace $W$. Visit triples in deterministic order. Whenever all three vectors of a triple lie outside $W$, add all three to the span. Let $L$ count these additions of triples. A covered triple stays covered as the span grows. Compare with a fixed optimum cover $B^*$. From each added triple, pick one member of $B^*$. Its vector lies outside the span of all earlier additions and is therefore independent of the previously picked vectors. Thus $L\le\kappa$. At most three dimensions were added per round. Taking all variables in the final span gives a valid cover, proving

$$
L\le\kappa\le r\le 3L\le 3\kappa.
$$

The code gives priority to triples with an extracted parity equation, breaking ties by variable numbers. It also tests the span of all variables in extracted ternary parity rows and uses it only if it covers every triple with smaller rank. The inequality remains true for the selected span. The second candidate was added after the basic greedy policy spent two extra bits on a three-master example. Both ranks are recorded.

Building the span, testing coverage and computing coordinates take polynomial time. A polynomial-time preprocessing step therefore yields a solver bounded by

$$
T(N)\le \mathrm{poly}(N)\,2^{3\kappa}.
$$

For any family with $\kappa\le c\log_2N$, this is polynomial including discovery. The solver never needs an optimum cover to obtain this guarantee. As an edge case, a formula with only binary clauses has $\kappa=0$ and is handled in one trial.

### Exact threshold test

To ask if $\kappa\le h$, branch on one variable at a time in the first uncovered triple. A feasible extension must contain at least one of its three vectors. Every choice increases dimension by exactly one. Equivalently project every remaining vector into the quotient by that one-dimensional space and recurse. Identical projected vectors require only one branch. The search tree has at most $(3^{h+1}-1)/2$ nodes. A negative result at this stage means **no qualifying cover for these vectors**. It never declares the input UNSAT.

With $h=\lfloor c\log_2 N\rfloor$, $3^h\le N^{c\log_2 3}$, so this threshold search is polynomial for a fixed $c$. Trying successive thresholds until success also gives an exact solver with cost $\mathrm{poly}(N)(3^\kappa+2^\kappa)$. The search for an optimum is not known to cost polynomial time independently of $\kappa$. The greedy construction already has polynomial preprocessing. The C++ follow-up is limited to 63 variables. The mathematical argument has no such bound.

## 3. A strict 3-CNF family where the new count is exactly logarithmic

Choose $k\ge2$ and $L=2^k-1$. Use a dial $s_I$ for each nonempty subset $I$ of the $k$ basis indices. Singletons are the master bits. For every larger subset use the equation

$$
s_I=s_{\{\min I\}}\oplus s_{I\setminus\{\min I\}}.
$$

Encode each equation by the four clauses excluding the wrong parity. Each switch is in a private triple with two fresh dials $x_I,y_I$. Use both the all-positive and the all-negative clauses, requiring that the triple contain both bit values.

**Impose a required literal $t$ on a switch.** Add three fresh dials $p,q,r$. For each of their three pairs $u,v$, add $(t\lor u\lor v)$ and $(t\lor\neg u\lor\neg v)$. If $t$ is false, all three fresh bits must be pairwise different, which is impossible. If $t$ is true, they are unrestricted. Require every master to be one. Require the full-set switch to be $k\bmod 2$ for the solvable case or its opposite for the impossible case. A solvable witness sets each switch to the parity of its subset size and each private pair to 0 and 1.

The family has $n=3L+3(k+1)$ variables and $m=4(L-k)+2L+6(k+1)$ clauses. The implemented extraction recognizes exactly $L-k$ independent equations, since each has a new output in increasing subset size order. The remaining pairs of clauses differ in at least two signs and introduce no additional rows by these rules. Total linear nullity is $k+2L+3(k+1)$, which grows linearly in $n$.

Choosing all switches covers every triple with rank $k$. The $L$ private triples are disjoint, so any ordinary variable cover requires at least $L$ variables. The $k$ singleton private triples have disjoint coordinate supports in the free basis. Taking one vector from each already costs $k$ dimensions. Hence

$$
\kappa=k=\log_2(L+1).
$$

There are at most $2^k=L+1$ binary subproblems. This is a bound on the selected method. The constructed family has shorter specialized proofs, for instance directly recognizing the forced triangles. We do not claim that any solver must make $2^k$ trials.

## 4. A limit that persists even with every true affine equation

The next family shows why Theorem 1 cannot by itself prove P = NP. The lower bound concerns covers of the **original triples** using equations true on all keys. It does not apply to arbitrary replacements that preserve only satisfiability.

### Construction

Take a nonempty strict 3-CNF $H$ on $n$ used variables with $m$ clauses. Choose an integer $b\ge1$ and introduce $2b$ selector dials $s_i,t_j$ for $1\le i,j\le b$. Each cell $(i,j)$ has four private copies of the data variables of $H$, indexed by corners $(a,d)\in\{0,1\}^2$. No two cells share data or helper dials. In that corner put $g=s_i\oplus a$ and $h=t_j\oplus d$. These are signed literals, true on a mismatch. For each copied clause $P\lor Q\lor R$, introduce private helpers $u,v$ and use

$$
(g\lor P\lor u)\land(\neg u\lor Q\lor v)\land(\neg v\lor R\lor h).
$$

Existentially eliminating $u,v$ gives $g\lor h\lor P\lor Q\lor R$. Indeed if all five literals are false, the first clause forces $u=1$, the second forces $v=1$ and the third fails. If $g$ or $P$ holds use $u=v=0$. If $h$ or $R$ holds use $u=v=1$. If $Q$ holds use $u=1,v=0$.

The pair $(s_i,t_j)$ activates the matching corner in each cell. Its data must solve $H$. The other three corners have a true guard, allowing arbitrary data. Conversely, if $H$ has a key, assigning it to every copy works for all selectors after choosing helpers. The constructed instance $G_b(H)$ is therefore satisfiable exactly when $H$ is. It has

$$
V=2b+b^2(4n+8m),\qquad M=12mb^2.
$$

This is a polynomial reduction for $b=1$ or any polynomially bounded $b$. In particular, it is NP-hard to distinguish the impossible outputs from the flexible solvable outputs described below. This is a promise-gap statement. It makes no claim about the time needed to solve any one constructed lock.

### Theorem 2 · Every pair has a full square of working keys

Assume $H$ has a key $w$. Choose any two distinct coordinates of $G_b(H)$, including helpers and selectors. We can fix **all other coordinates identically** so that each of the four settings of the chosen pair is a key. Each pair may have a different fixed background. The proof uses $w$ only to show existence.

Call the chosen coordinates the axes. For copies containing no chosen data or helper, set the data to $w$. In each gadget one of $P,Q,R$ is true, so its helpers can be fixed independently of the selectors by the preceding construction.

1. If both axes are selectors, that already suffices.
2. If all chosen nonselectors have the same corner label $(a,d)$, set all unchosen selectors in the first bank to $1-a$ and all unchosen selectors in the second bank to $1-d$. With two nonselector axes both guards in affected copies are true. With one selector axis at least one guard stays true throughout.
3. If two nonselectors have different corner labels, set both banks uniformly to any third corner. In each affected copy at least one guard stays true, and there is only one chosen axis per affected copy.

A gadget with no free helper in an affected copy is satisfied for any data by choosing $u=v=0$ when $g$ stays true or $u=v=1$ when $h$ stays true. In a gadget with a free helper we want both ends $g\lor P$ and $h\lor R$ fixed true. Where a guard is not fixed true, set its end literal true. This is possible because in that case there is a single nonselector axis in that copy and it is a helper. When two chosen helpers lie in the same copy both guards already hold. If only $u$ is free set $v=1$. If only $v$ is free set $u=0$. If both are free in the same gadget, set $Q$ true. No data axis is then present. These fixed literals satisfy all three clauses throughout the square. This covers every possible pair.

Ordinary pairwise extendibility would allow a different background for each of the four settings. That weaker property alone would not exclude a global XOR constraint. For example, even parity on three bits allows every pair of values but determines the third. The common background is the decisive extra property here. For related work on robust satisfiability see [5,6].

### Consequences for low-degree algebra and repair

On Boolean inputs reduce $x_i^2=x_i$. A multilinear polynomial of degree at most two over $\mathbb F_2$ has the form

$$
P(x)=a+\sum_i b_i x_i+\sum_{i<j}c_{ij}x_ix_j.
$$

If it vanishes on every key, add its four evaluations on the square for axes $i,j$ modulo two. Everything cancels except $c_{ij}$. Every such coefficient must vanish. Comparing two adjacent corners then forces each $b_i=0$. Evaluating one key forces $a=0$. This also works over any field using alternating differences. It excludes nontrivial global affine and quadratic equalities on the original variables. It does **not** exclude nonlinear reasoning, conditional equations after restrictions, proof systems that introduce variables, or higher-degree relationships. Each triple already supplies a degree-three condition.

If each variable occurs in both signs, no one-dial overwrite works for every key either. Pick a clause containing the opposite of the proposed setting. The other two literals can both be false in a key by Theorem 2, so changing only this dial breaks that clause. The sign condition holds when the source has both signs for each variable. The selector and helper dials already have both signs. Every individual setting is nevertheless safe in the weaker sense of retaining at least one key.

### Consequences for logarithmic rank, pinning and separation

Take one middle clause from each corner in each cell. These $4b^2$ clauses have pairwise disjoint variables. All affine consequences on the solvable side are trivial, so the rank of a set of original coordinates is its cardinality. Hence $\kappa\ge4b^2$ even when granted all true affine equations. For a fixed solvable $H$, $V=\Theta(b^2)$ and the explicit DIMACS bit length is $\Theta(b^2\log b)$. This violates $\kappa\le c\log_2 N$ for every fixed $c$ for sufficiently large $b$.

**After pinning.** Fix any $d<b$ variables while preserving satisfiability. Discard from consideration each row of a pinned row selector, each column of a pinned column selector, and both the row and column of each cell with a private pin. At least $b-d$ rows and $b-d$ columns remain. Every solution on this intact rectangle extends to a solution respecting the pins. Start with a key respecting the pins, replace the intact rectangle including its selectors, keep the cells with pins unchanged, and refill all other unpinned crossing cells with $w$ and compatible helpers. No pinned cell has a replaced selector. This proves that the projection onto the intact rectangle has full affine span by the same square argument.

Consequently, if the intact original triples are retained, their disjoint middle clauses still require rank at least $4(b-d)^2$. Even affine equations involving outside dials cannot reduce the rank of that projection. The result concerns conditioning and direct simplification of pinned literals. Stronger equisatisfiable rewrites may discard those clauses.

**No small balanced separator of the initial graph.** In the primal graph join two dials appearing together in a clause. Delete $d<b/4$ vertices and use the same intact rectangle. All its vertices are connected. Each gadget connects a row selector to a column selector by the path $s_i,u,v,t_j$. Each used data dial is adjacent to a helper. There are at least $(b-d)^2(4n+8m)+2(b-d)>V/2$ remaining vertices in this component. Thus even the initial graph has no constant-size balanced separator as $b$ grows. This bound is on the displayed encoding, not on all equivalent encodings. Recursive decomposition is a separate approach [7].

**What a stronger method can do.** On the recognized family, keep just one source $H$ and use any returned key to fill every copy. An output key also gives a key of $H$ by reading one active corner. This rewrite needs the construction layout or a checked recognition of it. It demonstrates exactly why high affine dimension is not a universal hardness certificate. Nothing here proves an unconditional superpolynomial lower bound on general SAT.

## 5. Sources and scope

The rank argument and guarded construction above are provided with their own proofs for review. The following are background and related results. The links do not imply endorsement or priority for these formulations.

1. Stephen Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), especially pp. 4–5 on reductions and 3-SAT.
2. Bengt Aspvall, Michael F. Plass and Robert Endre Tarjan, [A Linear-Time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf), 1979. Implication graphs and 2-SAT.
3. Naomi Nishimura, Prabhakar Ragde and Stefan Szeider, [Detecting Backdoor Sets with Respect to Horn and Binary Clauses](https://ac.tuwien.ac.at/files/pub/nishimura-ragde-szeider-2004.pdf), SAT 2004. Strong backdoors and parameterized search.
4. Syed Mohammad Meesum, Fahad Panolan, Saket Saurabh and Meirav Zehavi, [Rank Vertex Cover as a Natural Problem for Algebraic Compression](https://arxiv.org/abs/1705.02822), 2017. Rank as the cost of a graph cover. Our sets are clause triples.
5. Georg Gottlob, [On Minimal Constraint Networks](https://www.cs.ox.ac.uk/files/4439/GottlobMinimalCP11.pdf), Section 3.1. Extending small partial assignments.
6. Lucy Ham, [Gap theorems for robust satisfiability](https://arxiv.org/abs/1610.09574), 2017. Hard promise gaps and robustness.
7. Nikolas Mählmann, Sebastian Siebertz and Alexandre Vigny, [Recursive Backdoors for SAT](https://arxiv.org/abs/2102.04707), 2021. Recursing on disconnected pieces.
8. Andrei A. Bulatov and Akbar Rafiey, [On the Complexity of CSP-based Ideal Membership Problems](https://arxiv.org/abs/2011.03700), 2021. Background on polynomial constraints and ideals. The square proof here uses only finite differences.
