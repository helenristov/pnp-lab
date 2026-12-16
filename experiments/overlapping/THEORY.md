# What parity leaves out

**Lock Lab · Note 19 · Mathematical appendix · 15 December 2026**

These are arguments for independent review. No priority claim is intended. Sections 2 and 3 restrict what the candidate generator may see. Section 4 gives it the entire signed input. Section 5 restricts how a particular reduction must be certified. Keeping those three models distinct is essential.

## 1. What must a shortcut do?

Write $F$ for a conjunction of $m$ clauses on $n$ variables, with three distinct variables in each clause. Let $N$ be its bit length with variables numbered densely. In binary linear algebra use $\mathbb F_2$, with $+$ denoting XOR. Use $A$ for the $m$ by $n$ incidence matrix. Write $b_j=1+(\text{number of negated literals in row }j)\bmod 2$. For an assignment $x$, define

$$e(x)=Ax+b.$$

A zero in $e$ means an odd number of true literals in the row, so the clause holds. A one means zero **or** two true literals. At a valid key, a one always means two. Thus $e$ needs the original clauses for interpretation. The related odd system $Ax=b$ is a sufficient test. Inconsistency alone gives no UNSAT result.

A candidate generator can list one or more exception vectors, lift each by Gaussian elimination, then test every original clause. If $\operatorname{rank} A=n$, each compatible vector has one lift. In general each compatible vector has $2^{n-\operatorname{rank}A}$ lifts. If a generator and decoder use a common polynomial time bound per candidate on every input and guarantee at least one key on every satisfiable input, then an $r$-bit index gives

$$T(N)\leq \operatorname{poly}(N)(1+2^r).$$

A universal $r\le c\log_2N$ under these hypotheses proves P = NP. It is enough to preserve one key. A short description after finding a key gives no bound on discovery.

**Why even full column rank is a serious test.** As in Note 18, for each original variable $x$ add private $p,q,r$ and all four positive triples on those four variables. Setting $p=q=r=1$ extends either bit. The added matrix is block diagonal with blocks $J+I$ of order four. Each squares to the identity over $\mathbb F_2$. The new formula has full column rank and preserves satisfiability. Consequently a universal polynomial-time list of polynomially many explicit masks for this rank class suffices for arbitrary 3-SAT. Conversely, if P = NP, decide SAT and fix the dials one by one using the decision algorithm, then emit one successful mask if a key exists.

## 2. A worst-case separation even for a single desired key

**Proposition.** Fix $n\ge4$ with $3\nmid n$. There exist $2^n$ formulas with the same ordered $(A,b)$, each with full column rank, one key and $2n$ exceptions at that key. The successful masks are pairwise distinct.

**Construction.** Choose a hidden string $h$. At each cyclic position $i$, let $L_i$ be the literal true exactly when $x_i=h_i$. Include all four choices of signs on the other two variables in

$$L_i\vee(\pm x_{i+1})\vee(\pm x_{i+2}).$$

Here a minus sign means Boolean negation. Sort the block by its right-hand bit, two zeroes followed by two ones. Every row of that block has the same unsigned support. If $L_i$ is false, exactly one of the four choices fails. Thus the block forces $x_i=h_i$. Every assignment, valid or invalid, gives two exceptions in each block. For a kernel vector $u$, XOR consecutive row equations to obtain $u_i=u_{i+3}$. All entries coincide by coprimality and the triple equation makes the common value zero. Hence the map from assignments to masks is injective.

A device that sees just $(A,b)$ and emits $L$ explicit masks can succeed on at most $L$ of these locks. The same holds for an arbitrary overlapping or nonlinear decoder with $L$ possible outputs. With $t$ extra binary answers from the omitted information, at most $2^t$ transcripts occur. Thus, to succeed on every lock,

$$L\,2^t\ge 2^n.$$

For a uniform hidden string, success is at most $\min(1,L2^t/2^n)$ even with independent random coins, by fixing the coins first. Yes/no candidate tests up to the first success can be counted in $L$ by following the all-no path. A failed test that identifies violated clauses supplies richer information. The bound also counts any information encoded in formatting or ordering. On the signed input a simple scan reads each forced bit. The experiment checks every possible assignment on all 1,456 locks at five sizes. This example has repeated supports. Section 4 removes that feature.

## 3. An average-case limit for the parity summary

**Claim for review.** Draw a uniform planted key $X$ and $m=4.26n+O(1)$ independent, uniform three-element subsets of $[n]$. For each support, independently draw the signs uniformly from the seven satisfying orientations for $X$. A rule observing just $(A,b)$, with unlimited computation and independent coins, outputs a list of at most $2^{0.03n}$ masks. The probability that **any** mask admits **any** satisfying lift is $2^{-\Omega(n)}$. This is an asymptotic statement in the planted distribution. The empirical benchmark elsewhere uses independent unbiased signs, a different distribution.

### 3.1. A near candidate

First consider lists of at most $L\le 2^{0.031n}$ complete assignments. Fix the coins. Given $A,X$, the entries of $E=e(X)$ are independent Bernoulli variables with probability $3/7$ of one, and $b=AX+E$. Let $\alpha=4.26$, $\delta=0.23$, $\tau=0.37$ and $\rho=0.025$. Write $h$ for binary entropy and $D$ for base-two binary relative entropy,

$$D(u\Vert v)=u\log_2(u/v)+(1-u)\log_2((1-u)/(1-v)).$$

The binomial lower-tail bound gives $\Pr(|E|<\tau m)\le 2^{-mD(\tau\Vert3/7)}$. On the complement, for a fixed $A$ every joint point $(X,b)$ has conditional probability at most

$$2^{-n}(4/7)^m(3/4)^{\tau m}.$$

For each of at most $2^m$ strings $b$, take the Hamming balls of radius $\lfloor\delta n\rfloor$ about the listed assignments. Each contains at most $2^{nh(\delta)}$ possible planted strings. Multiplying by the point bound gives the following bound on a close candidate outside the exceptional tail,

$$ L\,2^{-n[1-h(\delta)-\alpha(\log_2(8/7)+\tau\log_2(3/4))]+O(1)}.$$

This argument allows the list to depend on every observed parity bit.

### 3.2. A far candidate

For any fixed difference set $S$ of size at least $\delta n$, consider $y=X+1_S$. Call a row exposed when it intersects $S$ and $e_j(y)=1$. An odd intersection requires $E_j=0$ and a positive even intersection requires $E_j=1$. For fixed $S$, exposure events are independent across rows, with probability at least

$$p=(3/7)(1-(1-\delta)^3)>0.2329.$$

Within a support, sampling without replacement can only reduce the probability of missing $S$. Union-bounding the binomial lower tail over all at most $2^n$ difference sets costs at most $2^{n-mD(\rho\Vert p)}$. Outside that event, every far candidate has at least $\rho m$ exposed rows, including candidates selected after looking at the summary.

Now condition on $A,b,X$. Good exposure is determined by these data. Signs in different rows remain independent, each uniform among three or four allowed orientations. In an exposed row the unique orientation falsifying $y$ has the observed parity because $e_j(y)=1$. It satisfies $X$ because the row intersects $S$. Hence the conditional chance of falsifying $y$ on that row is at least $1/4$. The probability any listed far candidate satisfies all rows is at most $L(3/4)^{\rho m}$ on the good event.

The four positive exponential rates per variable before charging the list are respectively $0.04365095$, $0.05550277$, $0.09426332$ and $0.04420149$, rounded down. Only the second and fourth terms pay the list factor. All rates stay positive for the stated assignment list. The script examples.py evaluates the constants. The bounds need not be informative at the experimental sizes.

### 3.3. From explicit assignments to masks

It remains to bound the number of lifts without assuming full rank. For any fixed string of weight $dn$, an independently sampled triple with replacement has odd intersection probability $g(d)=(1-(1-2d)^3)/2$. Conditioning on distinct indices changes this probability by at most $3/n$ by coupling. The chance that any nonzero kernel vector has weight at least $0.001n$ is at most

$$\sum_{d\in\{0,1/n,\ldots,1\},\,d\ge0.001}2^{n h(d)}\exp(-m(g(d)-3/n)).$$

The exponent is uniformly negative at linear scale. For $0.001\le d\le0.05$, $g(d)\ge 3d(0.95)^2$ and $h(d)\le d\log_2(\mathrm e/0.001)$. For $0.05\le d\le0.1$ use $g(d)\ge0.1355$ and $h(d)\le h(0.1)$. For $0.1\le d\le1$ use $g(d)\ge0.244$ and $h(d)\le1$. Each interval gives $h(d)<\alpha g(d)/\ln 2$ with a fixed positive margin. Summing at most $n+1$ terms preserves exponential decay.

Except with exponentially small probability, nullity is then below $0.001n$. Indeed the sum of a reduced echelon basis has a one in every pivot column. Expanding each proposed mask into all its possible lifts, and emitting nothing when nullity is too large, gives the assignment-list bound in Sections 3.1–3.2. Adding the exceptional probability proves the claim. Equivalently an $r$-bit mask index and $t$ additional bits of any kind still fail with high probability when $r+t\le0.03n$, by taking the union of the lists for every possible transcript. The rule may validate the proposed masks against all clauses at the end.

This argument limits an information channel. A full SAT algorithm reads the omitted signs in linear input time. It is free to compute much richer summaries. The argument gives no general computational lower bound.

## 4. A constructed family with logarithmically many discoverable choices

**Proposed theorem for review.** For arbitrarily large even $s$ there is a common ordered $(A,b)$ with $n=2s$ variables and $\Theta(s)$ triples on pairwise distinct supports, and at least $2^{s/4}$ signings with disjoint key sets. For each signing the masks at the keys form an affine space of dimension $k=\Theta(\log n)$. Every key has $\Omega(n)$ exceptions. Two basis directions each affect linearly many rows, with a linear overlap. All keys are recoverable in polynomial time from the signed input alone. Moreover every certified first substitution on between 1 and $n/16$ variables, under the rule in Section 5, requires resolution length $2^{\Omega(n)}$.

The construction combines the core of Lock Lab Note 17 with new clauses that tie dials together. This is an existence argument. The finite examples exercise decoding, without imposing the large-girth conditions in the proof.

### 4.1. Clauses and their meanings

Use $s$ core variables $y_i$ and $s$ auxiliary variables $z_i$. We describe a reference orientation. All variables can subsequently be renamed and complemented consistently. Clause order and within-row order may be scrambled in common across the signings.

1. **Core.** For every $i$, take eight independently sampled rows of each kind below. Partners $j,k$ in a row are distinct, ordered and uniform outside $i$. Take another $20s$ independent uniform triples on distinct core variables with signs uniform among the four patterns with an odd number of positive literals. The all-ones core gives odd truth count on every core clause.

$$ (y_i\vee\neg y_j\vee\neg y_k),\qquad(\neg y_i\vee y_j\vee\neg y_k). $$

2. **Anchors.** Give each $z_i$ ten rows, five per bit $t$, with fresh random draws of two distinct core partners. Write $L_t(z)$ for the literal true when $z=t$. The row is $L_t(z_i)\vee(a y_j)\vee(a y_k)$ with both core signs equal. Its parity bit is $b=t$ regardless of $a$. When the core is all ones, two negative signs force $z_i=t$ and two positive signs impose nothing. For a pinned dial with target $h_i$, use negatives just for $t=h_i$. For a free dial use positives throughout. The choice of free groups is specified below.
3. **Implications.** Take independent uniform permutations $\pi,\rho$ of $[s]$. Keep the links
$$ \neg z_i\vee z_{\pi(i)}\vee\neg y_{\rho(i)} $$
on two cycles of $\pi$ with lengths between $s/4$ and $s/3$ and on all cycles of lengths $6$ through $\lfloor\sqrt{s}\rfloor$. Use the two least minima as a tie rule among the long cycles. Assume $s$ large enough that the ranges are disjoint. Dials on retained cycles are free, the rest pinned. Under the core setting, each cycle consists of implications, so its dials must all agree. Both orientations of each whole cycle are permitted.
4. **Rows coupling the long cycles.** Sample a uniform perfect matching on the auxiliary variables, independently of the permutations. For each pair take a fresh uniform core variable $y_j$. Keep the triple $z_i\vee z_l\vee y_j$ just for pairs across the two long cycles. It is satisfied under the core setting, but its exception bit is the XOR of the two cycle bits.

The support choices are made before assigning the pin targets. Some short incidence cycles will be trimmed without deleting any retained implication. The same trimming is used for every signing.

### 4.2. The required permutations have positive probability

For a uniform permutation the expected number of cycles of length $j$ is $1/j$ by counting ordered cyclic lists. Counting disjoint ordered pairs gives expectation $1/(jl)$ for distinct cycles of lengths $j,l$ when $j+l\le s$, including the falling factorial count when lengths coincide. Thus the expected number of ordered pairs in the long interval is bounded away from zero. There are at most 12 such ordered pairs, so the event of having two has probability bounded below by a constant.

Let $B$ count cycles of lengths 6 through $\lfloor\sqrt s\rfloor$. The same calculation gives $\mathbb E B=\frac12\ln s+O(1)$ and $\operatorname{Var}B=\mathbb E B$. Chebyshev gives $\frac14\ln s\le B\le\frac34\ln s$ with probability tending to one. Their expected total length is $O(\sqrt s)$, so they occupy at most $s^{3/4}$ vertices with probability tending to one. Thus there are at least $s/4$ pinned dials for large $s$. Conditional on the chosen long cycles of sizes $a,b$, their number of matching edges has expectation $ab/(s-1)$ and variance $O(s)$. Sum indicator variances, discard negative covariances at shared endpoints and use joint probability $1/((s-1)(s-3))$ on disjoint pairs. Hence linearly many crossing rows survive before trimming.

### 4.3. Expansion and short cycles

Use the incidence graph with one vertex per row, one per variable and one edge per occurrence. For a small fixed $\eta>0$, with high probability every $t\le\eta s$ retained rows cover more than $7t/4$ variables. Here is a counting argument that allows the permutation dependencies.

First overcount using candidate links for all $i$ and all matching pairs, even those later discarded. At this step an unselected fixed point of $\pi$ may give a repeated slot. Only retained triples enter the final graph. Fix $r=\lfloor7t/4\rfloor$ variables. At most $27r$ owner, anchor and link labels have their prescribed variable inside the set. Each needs two other hits, giving a factor at most $(r/s)^2$. The $20s+s/2$ remaining labels each need three, with factor at most $(r/s)^3$. These product upper bounds hold jointly for any selection of distinct labels. For permutation draws the joint probability of $d$ hits among $u$ permitted positions is $(u)_d/(s)_d\le(u/s)^d$, using falling factorials. Use independent permutations for link targets and core labels, and an independent random ordering into consecutive pairs for the matching. For core rows whose owner is fixed inside the set, the pool contains at most $r-1$ permitted partners among $s-1$.

By summing over $t$-subsets of labels and over the variable sets, the failure probability at $t$ is at most

$$\binom{2s}{r}\left(\frac{48\mathrm e r^3}{t s^2}\right)^t\le [C(t/s)^{1/4}]^t.$$

Here $t\le r\le7t/4$. Choose $\eta$ small enough that $C\eta^{1/4}<1/2$ and split the sum at $\sqrt s$ to obtain $o(1)$.

For a bounded incidence pattern with $v$ variable nodes, $h$ row nodes and $l$ edges, the expected number of injective embeddings is $O(s^{v+h-l})$. To see this, choose the variable images in at most $(2s)^v$ ways. At a row node of prescribed degree $d$, only constantly many labels have a prescribed owner among the requested variables, saving one random hit. Other labels have $O(s)$ choices and need $d$ hits. Sum over the boundedly many assignments of requested neighbors to slots. For distinct labels any $a$ specified random slots jointly cost $O(s^{-a})$ or are incompatible, using reciprocal falling factorials for each permutation. Hence each row contributes a factor $O(s^{1-d})$ in the joint count. This controls the retained, simple incidence graph even when the larger collection is used for counting.

Simple incidence cycles of lengths four through ten therefore have bounded expected total. Two different such cycles at graph distance at most two, together with a shortest connection if needed, form one of finitely many connected patterns with at least two independent cycles. Their total expected count is $O(1/s)$. With high probability there are at most $\sqrt s$ short cycles and no pair is so close. A cycle formed exclusively of retained link rows would have length at least twelve. Core endpoints there each occur once by bijectivity of $\rho$. Delete one **non-link** row on each short cycle. No variable loses more than one incident row. Expansion persists, girth exceeds ten and no two rows share a pair of variables.

### 4.4. Why the core is unique after trimming

For every nonempty set $U$ of at most $s/8$ core dials, with high probability some owner in $U$ has at least three rows of each kind with both partners outside $U$, before trimming. At fixed size $u$, failure for one owner requires at least six affected rows in one group. Its probability is at most $2\binom86(2u/s)^6$. For fixed $U$ different owners draw independently. After summing over sets the bound is

$$\sum_{1\le u\le s/8}[3584\mathrm e(u/s)^5]^u=o(1).$$

The bracket is below $0.30$ at the endpoint and tends uniformly to zero for $u\le\sqrt s$. At least two rows per sign remain for a suitable owner after trimming. Changing just $U$ from the all-ones core then falsifies its positive-owner row.

For a larger change, an independent extra row is false exactly when the intersection with the changed set is odd and the positives occupy precisely that intersection. Its probability is at least $(1-(3/4)^3)/8-O(1/s)>1/16$ for large $s$. For any fixed change, the probability that at most $\sqrt s$ of the $20s$ extra rows fail is at most $\exp(-1.25s+o(s))$ by the binomial tail (or sum its first $\lfloor\sqrt s\rfloor+1$ terms). A union bound over $2^s$ changes still tends to zero. Trimming cannot remove all failures. These high-probability properties hold simultaneously with the positive-probability long-cycle event.

### 4.5. Recovering all keys without a supplied partition

Core variables have degree at least 15 and auxiliary variables at most 13. Recover the partition by counting. All core-only clauses have odd truth count at the unique core key. Every solution of their odd equations satisfies those clauses. Consequently the core matrix has full column rank and elimination recovers the core. Global complementation of any subset of variables simply changes the corresponding literal signs and the recovered coordinates.

Substitute the core setting into the **original signed** clauses. Propagate the pinned units. Choose any remaining variable, try both settings and propagate each branch. A one travels forward around the cycle and a zero travels backward. The statement is unchanged under signed renaming. Each choice resolves precisely one cycle. Each complete candidate is checked explicitly. For this family

$$k=2+B=\Theta(\log s),\qquad |K|=2^k,\qquad T(N)\le\operatorname{poly}(N)2^k.$$

Every key is generated. An implementation can cap the levels at $\lfloor\log_2 N\rfloor$, sufficient here for all large $s$. On arbitrary inputs the odd-core guess could exclude keys. Its failure must give OPEN unless supported by an additional proof.

The full incidence matrix has rank $2s$, by core rank and one surviving anchor per auxiliary variable. Thus the $k$ independent cycle directions map injectively into the exception space. Every auxiliary dial contributes at least four exceptions among the anchors regardless of its allowed setting. Each free cycle flips every anchor bit in that cycle. Every retained crossing row changes under either long-cycle flip. The intersection of these two supports has size $\Theta(s)$ even after trimming. All targets off the cycles can be chosen independently without changing $(A,b)$, giving disjoint key sets for at least $2^{s/4}$ signings. This also proves the parity-only list obstruction with distinct supports.

### 4.6. Stronger test with binding overlaps and identical SAT and UNSAT summaries

A limitation of the first version is that the core already satisfies the crossing rows. We can make the same overlaps constrain the key. Orient each such row from the first long cycle to the second. Denote their common bits by $P,Q$. On the same ordered supports replace every crossing row as follows,

$$ (z_i\vee z_l\vee y_j)\quad\longmapsto\quad
(\neg z_i\vee z_l\vee\neg y_j). $$

Two literal signs change, so $(A,b)$ is identical in the two versions, even after a common signed permutation. The new rows enforce $P\Rightarrow Q$. The formerly legal pair $10$ is ruled out. The other three pairs remain. Each surviving crossing bit is still $P+Q$. It takes both values on these three choices. The changed rows collectively bind the two cycles, although after substitution they repeat the same implication. The exact key count and the dimension of the smallest affine space containing their masks are now

$$ |K_{\mathrm{active}}|=3\cdot2^{k-2},\qquad
\dim\operatorname{aff} e(K_{\mathrm{active}})=k. $$

Indeed the three remaining pairs span the affine plane, the other cycles are independent, and $A$ is injective. The valid masks in this version are a proper subset of their affine hull. In particular all that affine information can leave the solver with a real choice to test. At least one crossing survives by the linear count after trimming.

For a third version, use the anchors to pin one representative of the first cycle to 1 and one of the second to 0. Change both core signs in the five anchors for the desired bit in each selected group. Again $(A,b)$ stays identical. At least four such pins per representative survive. The core has a unique value, the implications force both whole cycles, and every surviving crossing then fails. Hence the third version is UNSAT. We have three locks with the same ordered parity summary, respectively $2^k$, $3\cdot2^{k-2}$ and zero keys. **The summary alone cannot even decide satisfiability on these three variants.**

Under the promise that a formula belongs to the above families, the same degree test, elimination and bounded branching decide the satisfiable and impossible cases in polynomial time. The promise justifies the uniqueness of the original core, including in the impossible variant. On unrestricted input the algorithm cannot assume that every model satisfies the stronger odd equations. Its failure by itself yields OPEN. The finite tests use separate checked proofs of impossibility.

The supports and girth did not change. The width argument in Section 5 still applies to the active version. For the impossible version apply the same boundary and cost argument directly to the empty clause, which requires linear refutation width. The size–width inequality then gives an exponential resolution lower bound without any further restriction. Thus the promised family includes a genuine decision contrast. This is an argument about a specific proof system and a structured promise, subject to review.

### 4.7. What the finite controls test

At each $s$ in $24,32,48,64,96,128$ use two cycles of length $s/4$ plus $\lfloor\log_2(s/24)\rfloor$ cycles of length six. Directly match the two long cycles. Generate four independent support samples, each with two complementary pin targets off the cycles. Hide all labels and shuffle clauses and literal order. Generate the three variants using the same random draws and verify their parity rows are identical. These finite controls deliberately skip the asymptotic trimming argument. All 144 formulas were checked by a second search going to zero free variables with split certificates. They are separate from the 144 random benchmark formulas.

At 256 dials, for each of eight signings the three counts were 16, 12 and zero. All 32 changed crossing rows vary on the surviving 12 keys. The 792 varying rows include these 32, the 640 anchors on the large cycles and 120 on the small cycles. Each completed assignment is checked against the signed input. No claim of finite exponential proof complexity follows from these sizes.

## 5. Why a small certified substitution can still be expensive

Use precisely the proof rule from [Lock Lab Note 17](https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md). Simultaneously replace variables in a set $U$ by constants or signed copies of surviving variables, fixing the rest. Discard true clauses and tautologies, remove false literals and merge duplicates. Derive every surviving image clause absent from the input by ordinary resolution from the input, allowing weakening. No extension variables, arbitrary semantic inferences or strengthening by subsumption are included. The restriction on the rule matters even for an obviously correct choice.

**A new clause is unavoidable.** Let $1\le |U|\le n/16=s/8$. If $U$ meets the core, use the owner property for its core subset. Otherwise use any auxiliary variable in $U$ and its anchors. In either case one affected variable has rows of both signs with both partners outside $U$ and mutually disjoint partner pairs. A constant makes one of its literals false, leaving a new binary clause. A signed copy can use a row avoiding the copied variable. Its new triple differs from the original row and no other input row contains the same two partners, by girth. Certification therefore requires at least one new, non-tautological consequence of width at most three. If an image is not implied, that substitution has no certificate.

**Boundary.** Write $v(S)$ for the variable count in a row set $S$ of size $t$, and $\partial(S)$ for the variables appearing just once there. Expansion gives $|\partial(S)|\ge2v(S)-3t>t/2$ for $1\le t\le\eta s$. For $2\le t\le5$ the induced incidence graph is a forest, giving $v(S)\ge2t+1$ and $|\partial(S)|\ge t+2$. Thus $|\partial(S)|>3$ for all $2\le t\le\eta s$.

**From consequences to width.** For a derivable clause $D$, let $\mu(D)$ be the least number of input clauses implying $D$. Every boundary variable of a minimum witness set must occur in $D$. Otherwise remove its sole row, take a model of the rest falsifying $D$ by minimality, and adjust that variable to satisfy the removed row. Cost is subadditive under resolution and nonincreasing under weakening. A new non-tautological consequence of width at most three has cost greater than $\eta s$. Cost zero would mean a tautology, cost one would require containing an entire input triple, and the intermediate costs violate the boundary bound. The first proof line of cost above $\eta s/2$ therefore has cost at most $\eta s$ and width above $\eta s/4$.

**From width to length.** Restrict by the at most three bits falsifying $D$. A derivation of $D$ restricts to a refutation with no more lines, retaining stronger subclauses when a pivot disappears. A width-$w$ refutation of the restriction lifts to a derivation of $D$ of width at most $\max(3,w+3)$ by appending $D$ to each line and weakening the surviving axioms. Thus the restricted formula requires refutation width $\Omega(s)$. Its initial width is at most three. Weakening can be removed from a refutation by keeping subclauses. The size–width inequality of Ben-Sasson and Wigderson, Corollary 3.6, gives

$$S\ge\exp(\Omega((w-w_0)^2/n))=2^{\Omega(n)}.$$

This proves the claimed conditional length bound. There are certifiable moves, for example pinning a forced core bit to its unique value, since every original model already has that value. Ordinary resolution with weakening can derive any implied clause by refuting its falsifying restriction and lifting. The lower bound is about the cost of that derivation. The direct decoder verifies completed assignments by evaluating the clauses.

**Consequence for search trees.** On this family even a polynomial-size complete split-and-unit cover stopping at $O(\log N)$ free variables would contradict the lower bound. Expand the remaining bits at each retained leaf by exhaustive branching. Expand each forced assignment into a split with the wrong child closed by its reason clause. Restrict the resulting decision tree to the opposite of a forced core bit. No satisfying assignment survives, so each remaining path falsifies an input clause. Weakening that clause to forbid the path and resolving back up yields a polynomial-length refutation of the restriction. Lifting proves the forced unit cheaply. Thus no pivot score alone can make that complete cover mechanism universal. A procedure that only needs one successful path can avoid this particular argument.

## 6. Reproducing the experimental algorithm

At each node first apply ordinary unit propagation. If a contradiction appears, close the node. For a cover, retain the partial assignment when the number of free variables is at most $q=\lfloor\log_2 N\rfloor$. Otherwise split on a selected variable, true then false. Keep both children. A complete tree partitions every model among disjoint leaves. If even one required node would exceed $n^2$ visits, return OPEN and discard the partial cover. Root, conflicts and retained leaves all count. The decision variant uses $q=0$ and returns at the first verified key. An UNSAT answer requires closing every branch.

For a literal $l$ in the remaining unsatisfied binary or ternary clauses, put $d_l=1+8c_2(l)+c_3(l)$, where $c_j$ counts reduced clauses of length $j$ containing $l$. Put $\mu$ equal to the floor of the mean of these degrees over both signs of all free dials. Define

$$ H_l(d,\mu)=\mu^2+8\mu\sum_{(l\vee a)} d_{\neg a}+\sum_{(l\vee a\vee b)}d_{\neg a}d_{\neg b}.$$

Take $h_l=H_l(d,\mu)$. Round $256 h_l/\bar h$ to the nearest integer with half ties upward, clamping to $[1,2048]$, to obtain $u_l$. The mean $\bar h$ is over live signs. Set $g_l=H_l(u,256)$. The main rule maximizes $g_xg_{\neg x}$. Resolve ties by the lowest variable number. Integer representations are sized for the recorded runs.

* The count and balance variants use the sum and product of the two $d$ values, respectively.
* The signed two-pass variant uses the product at $h$. The unsigned two-pass variant uses the sum at $h$ and replaces neighbor weights by the floor of the mean of their two signs. That comparison changes two details.
* The matched three-pass control keeps the final product, normalization and number of passes. Both rounds use the floor of the neighbor's two-sign mean in place of the opposite weight. All variants still use signs for propagation and checking.

This is an adaptation of established branching ideas, especially weights for complementary literals. The score ranks candidate pivots. It never certifies an inference. If $u_i$ variables remain at leaf $i$ of a finished cover, the total capacity is at most $n^2 2^q\le n^2N$. Selecting the leaf by cumulative interval lengths and then its local assignment needs at most $\lceil\log_2(n^2N)\rceil$ bits. The total number of candidates and the time spent producing the cover matter. A timeout does not imply unsatisfiability.

**A concrete check.** For seed 17012809, row 196 is $\neg x_{39}\vee\neg x_{66}\vee x_{11}$, with $x_{11}=0$ on the retained cube. Its bit is $1+x_{39}+x_{66}$. Both $00$ and $11$ give bit one. At $00$ the clause holds and at $11$ it fails. The four residual clauses split into two groups of three dials and an unused seventh. If $x_{66}=0$ there are four choices for $(x_{39},x_{49})$, and if $x_{66}=1$ there is one. The same counts apply to $(x_{76},x_{98})$ according to $x_{31}$. Dial 63 is free, so exactly $5\cdot5\cdot2=50$ keys survive. The all-zero free tuple is a key. Changing only dial 31 violates a clause. The recorded difference vectors have binary rank seven. A general index needs six bits for 50 keys, while an affine envelope needs seven.

## Sources and scope

* E. Ben-Sasson and A. Wigderson, [Short Proofs Are Narrow — Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf), JACM 48(2), 2001, Theorem 3.5 and Corollary 3.6. The size–width step above uses the result for refutations.
* M. J. H. Heule and H. van Maaren, [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05-lah.pdf), Handbook of Satisfiability, 2nd edition, 2021, Chapter 5, especially Section 5.3. The present pivot implementation does not run their full solver.
* V. Feldman, W. Perkins and S. Vempala, [On the Complexity of Random Satisfiability Problems with Planted Solutions](https://arxiv.org/abs/1311.4821), 2018 revision. Background on planted distributions and recovery. Section 3 studies a different observation model and success event.
* [Lock Lab Note 17, proof appendix](https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md) and Lock Lab Note 18, *Many exceptions, few choices?*, [research draft](../exception-choices/THEORY.md). The latter supplies the parity convention and 328-case baseline. Reference data are in the archive.

The proposed arguments and experiments here are specific to this note. They do not establish either direction of P versus NP.
