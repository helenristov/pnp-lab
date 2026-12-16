# Note 18 | When many parity exceptions need few choices

**Mathematical appendix for review · 15 December 2026**

This is a proposed extension of [LockLab Note 17](https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md). The argument awaits independent review. No priority claim is made. All arithmetic in vector equations is over $\mathbb F_2$. Search and encoding bounds count all preprocessing. The formulas have three distinct variables per clause. Index live variables densely. The input length $N$ is in bits. The experiments take $N$ to be eight times the length of their canonical DIMACS text.

## 1. The information that remains

Let $F$ have $n$ variables, $m$ clauses, model set $K$, and binary incidence matrix $A$. In row $j$, let $b_j$ be one XOR the parity of the negative signs. Define $e(x)=Ax+b$. At a key a one means **exactly two true literals**. At a trial assignment a one can also mean a false clause. The odd equations are a stronger sufficient test, separate from parity identities logically implied by a CNF.

For $K\ne\emptyset$ and any $x_0\in K$, put $V=\mathrm{span}\{x+x_0:x\in K\}$. The smallest affine subspace containing all valid exception vectors is

$$
e(x_0)+AV,\qquad d=\dim V-\dim(V\cap\ker A).
$$

Indeed any affine superset contains the base point and all its translated differences. Its direction space must contain their span. Conversely the displayed space contains every point. Rank-nullity gives the dimension. This is the affine envelope idea [2] applied to the exception image. An affine **cover** can include false positives. A general index for $L$ distinct vectors needs at least $\lceil\log_2 L\rceil$ bits and a lookup table attains that bound if one already has the list. Neither observation supplies a cheap decoder.

### How to use a proposed description

Suppose a polynomial-time procedure outputs a set containing the exceptions of at least one key whenever a key exists. First take the single affine set $u+\mathrm{im}\,B$ with independent columns of $B$. Let $H$ have a basis of the left null space of $A$ as its rows. Elimination gives $\ker H=\mathrm{im}\,A$. Solve

$$
HBz=H(b+u),\qquad Ax=b+u+Bz.
$$

If consistent, the exact number of free bits for jointly compatible pairs $(x,e)$ is

$$
r=\mathrm{rank}(B)-\mathrm{rank}(HB)+n-\mathrm{rank}(A).
$$

The first difference counts surviving error bits. Each compatible error has precisely $2^{n-\mathrm{rank}(A)}$ lifts. The assignments of different errors are disjoint because $e$ is a function. Always check every clause of $F$. The runtime is $\mathrm{poly}(N)(1+2^r)$ counting discovery, provided discovery is polynomial. For a polynomial list of spaces the analogous sum over consistent spaces suffices. A uniform maximum $r=O(\log N)$ suffices. Small kernel dimension is sufficient in this argument. It may be replaced by a different, proved efficient lift. On a promised or speculative space only, failure means OPEN. On a certified witness-preserving cover, exhaustion proves UNSAT. The distinction is essential.

If arbitrary errors are allowed just on a set $M$ of rows, solving the nonerased rows alone is equivalent. Here $r=n-\mathrm{rank}(A_{\bar M})$ for a consistent system. Once $x$ is chosen its exceptions on $M$ are fixed. This is related to standard erasure decoding [3]. Identifying a useful $M$ is additional work.

## 2. Three barriers and the exact universal target

### A connected family rules out indexing every pattern with logarithmically many bits

For $n\ge4$ not divisible by three, take the following pair at every cyclic index.

$$
(x_i\vee x_{i+1}\vee x_{i+2})\ \wedge\
(\neg x_i\vee x_{i+1}\vee x_{i+2}).
$$

The pair reduces to $x_{i+1}\vee x_{i+2}$. Every assignment has exactly one exception per pair. Fix odd-numbered dials to one and vary all even-numbered dials. This already gives at least $2^{\lfloor n/2\rfloor}$ models. In the homogeneous system, adding consecutive triple equations gives $x_i=x_{i+3}$. All entries are equal and the triple equation forces zero. Thus $A$ has full column rank, and distinct keys have distinct exception vectors. The all-ones key and all its one-bit changes are also valid, so the affine dimension of the valid errors is exactly $n$. Here $N=O(n\log n)$, and no decoder with $O(\log N)$ total index bits and one vector per index can emit every valid pattern. A short symbolic formula can still describe this set. One key is immediate.

### Even a known pattern for every model can leave an NP-complete lift

Start with monotone one-in-three SAT on distinct triples [4]. Complement the variables, turning exactly one into exactly two. For each triple $a,b,c$ include one positive clause and the four clauses that exclude the four odd assignments, in this order.

$$
(a\vee b\vee c),\quad(\neg a\vee b\vee c),\quad
(a\vee\neg b\vee c),\quad(a\vee b\vee\neg c),\quad
(\neg a\vee\neg b\vee\neg c).
$$

The last four force even parity. The positive clause forbids zero, so each triple must have exactly two ones. At every model the exception string is **10000 per block**. It is available before solving and covers every model even if there are none. The associated linear equations are all even triple equations and always admit the zero assignment, which fails the positive clause. Finding a valid lift of this specified vector, or deciding that none exists, therefore solves the original NP-complete problem. Membership in NP follows by checking $x$. In particular the lower bound concerns the worst case of **lifting**. It does not show an unconditional superpolynomial bound. Where repeated variable slots are allowed in the source, replace a repeated slot with a fresh copy and enforce equality by two exact-one triples $(x,u,v)$ and $(x',u,v)$ with fresh $u,v$. Both choices of the common bit extend.

### At full column rank the one-witness target is equivalent to P = NP

Take any strict 3-CNF. For each original variable $x$ introduce three private variables $p,q,r$. Add all four positive triples of that block and also $(\neg x\vee p\vee q)$. Setting $p=q=r=1$ extends either value of $x$, so the original answer is unchanged. The four positive rows give the matrix $J+I$ of order four over $\mathbb F_2$. Its square is $I$ since $J^2=4J=0$. The augmented matrix has full column rank. The opposite pair forces at least one exception per block at every assignment.

A uniform polynomial-time generator of polynomially many explicit exception candidates containing at least one valid pattern on every solvable full-rank formula would decide arbitrary 3-SAT by solving for each unique lift and checking it. The generator must halt within the same polynomial on impossible inputs. A logarithmic seed with a polynomial-time decoder has this property. Conversely if P = NP, polynomially many SAT queries fix one variable at a time and yield one key, hence its exception vector, or detect impossibility. This clarifies why a universal discovery theorem is the hard part. It does not rule out such a theorem.

## 3. Audit of Note 17's resolution argument

We checked the logic against Ben-Sasson and Wigderson [1, Theorem 3.5 and Corollary 3.6]. Their theorem applies to **refutations**. The following transfer matters.

Assume the clause-variable incidence graph has girth greater than ten, and that every set of $t\le\delta n$ rows touches $v>7t/4$ variables. For $t$ rows let $b'$ denote the number of variables with one incidence there. Then $b'\ge 2v-3t>t/2$. For $2\le t\le5$ the graph on the rows and their variables is a forest, so $v\ge2t+1$ and $b'\ge t+2$. In particular $b'>3$ for every $2\le t\le\delta n$.

For a derived clause $D$, take $\mu(D)$ to be the smallest size of an input subset implying it. A variable occurring once in a minimum support must occur in $D$. Otherwise, remove its sole row, take a model of the rest falsifying $D$ and set that one variable to satisfy the removed row. This contradicts implication. Every new implied, non-tautological clause of width at most three therefore has $\mu>\delta n$. Cost zero is impossible, and cost one would require containing an input triple and hence equaling it. A resolution line has cost at most the sum of its parent costs. Weakening cannot increase cost. For sufficiently large $n$, the first line with $\mu>\delta n/2$ has $\mu\le\delta n$ and hence width $>\delta n/4$.

Falsify the target $D$ with a partial assignment. Restriction of a length-$L$ derivation yields a refutation with at most $L$ lines, keeping subclauses when a pivot is fixed. Conversely a width-$w$ refutation of the restriction lifts by appending $D$ to each line, weakening original axioms as necessary. Its width is at most $\max(3,w+|D|)$. Thus the restricted formula has minimum refutation width $\Omega(n)$, input width at most three and at most $n$ variables. Removing weakenings by keeping stronger subclauses, [1] gives length at least $\exp(\Omega((w-w_0)^2/n))=2^{\Omega(n)}$. This lower-bounds proofs of new short consequences. Unrestricted SAT algorithms may use different operations. The hypotheses and quantifiers of both families in Note 17 are consistent with this argument. The probabilistic details below repeat the relevant checks, with stronger redundancy for the extension.

For the impossible family, resample all signs uniformly on the cleaned graph. At least $6n$ rows remain. The first-moment upper bound $2^n(7/8)^{6n}=o(1)$ gives an impossible signing. A minimal impossible subset has more than $\delta n$ rows by the support argument, hence $\Omega(n)$ live variables by expansion. A substitution eliminating any live variable that produced only existing clauses would leave a proper subset and hence a satisfiable formula. Lifting its key gives a contradiction. Every such certificate must therefore derive a new short clause.

## 4. Extension for review | a linear number of unavoidable exceptions

**Proposed theorem.** For arbitrarily large $n$ there are strict 3-CNFs on $n$ variables with $\Theta(n)$ clauses and one key for which:

1. Every assignment incurs at least $t=\Theta(n)$ parity exceptions. The key incurs exactly $t$.
2. A deterministic polynomial procedure reading only the clauses recovers the key. Its masking step uses just unsigned incidences and commutes with renaming variables, complementing variables and permuting clauses or literals. The remaining linear system has full column rank.
3. Any first simultaneous substitution of one through $\lfloor n/8\rfloor$ variables by constants or signed surviving variables, with ordinary resolution derivations of every new nontrivial image clause, needs $2^{\Omega(n)}$ lines if certified. The same lower bound holds for deriving a forced unit. We allow weakening, no extension variables, and no extra algebraic proof rules.

The construction **chooses the altered locations within the recognizable set**. This is a promise. No claim is made about arbitrary locations.

### 4.1. Mask computed from incidence alone

Freeze the original unsigned degrees. Assign each row the score tuple (sum of its three degrees, sorted list of these degrees), compared lexicographically. In each round select all rows that are strictly least at all three endpoints among remaining rows. Remove them and everything meeting them. Also discard rows tied for minimum at any endpoint in that round. Repeat until empty. A globally smallest row either wins or is discarded in a tie, so this takes polynomial time. All selected rows form a matching $M$ (pairwise disjoint variable sets). Discarded or adjacent rows are **retained** for the eventual algebra. Only $M$ is masked.

### 4.2. Robust supports and signs

Use the random model of Note 17 with eight rows of each type per owner $i$, each with an independently sampled ordered pair of different partners outside $i$.

$$
(x_i\vee\neg x_j\vee\neg x_k),\qquad
(\neg x_i\vee x_j\vee\neg x_k).
$$

Use **$40n$** additional independent uniformly sampled distinct-variable triples. Give each one an independent uniform signing with an odd number of positive literals. The starting key is all ones. We need the following events simultaneously.

* **Support expansion.** For $r=\lfloor 7t/4\rfloor$, the expected number of rows contained in a fixed set of $r$ variables is at most $16r(r/n)^2+40n(r/n)^3=56r^3/n^2$. Independence and the $t$-th factorial moment bound give probability at most $(56er^3/(tn^2))^t$ of containing $t$ rows. Multiplying by $(en/r)^r$ bounds the bad event by $[C(t/n)^{1/4}]^t$ for an absolute $C$. Choose small constant $\delta>0$ with $C\delta^{1/4}<1/2$. Summing first up to $\sqrt n$ and then to $\delta n$ gives $o(1)$.
* **Trimming.** An incidence pattern with $v$ variable vertices, $h$ row vertices and $l$ edges has expected injective count $O(n^{v+h-l})$ for bounded pattern size. Fix the variable images. Summed over row labels, the probability of hitting $d$ prescribed neighbors is $O(n^{1-d})$. Only constantly many owned rows have their owner among those neighbors and require one fewer hit. Other labels require all hits. Multiply the bounds using independence for distinct labels and upper-bound the sum of products by dropping the distinctness condition after factorization. Simple cycles of lengths four through ten thus have bounded total expectation. Two different such cycles at distance at most two form, with a shortest connecting path, a bounded connected pattern with at least two independent cycles, total expectation $O(1/n)$. With probability tending to one there are at most $\sqrt n$ short cycles, mutually at distance greater than two. Delete one row on each cycle. Each variable loses at most one incidence. Expansion persists and all partner pairs around a fixed owner are now disjoint.
* **Both signs.** For any $U$ of size $1\le s\le n/8$ some owner in $U$ has at least three rows of each type with both partners outside $U$, before trimming. For a fixed owner, failure needs at least six of eight pairs in one group to meet $U$, bounded by $2\binom86(2s/n)^6$. Independence across owners and a union bound give $\sum_s [3584e(s/n)^5]^s=o(1)$, since the bracket is below $0.30$ at $1/8$ and tends uniformly to zero up to $\sqrt n$. After trimming and ignoring any matching, at least one row of each type remains for that owner.
* **Many private rows.** For every such $U$, at least $4s$ of the $16s$ owned rows of its vertices have both partners outside $U$. Otherwise at least $12s$ pairs meet $U$. A union bound gives $\sum_s [e\,2^{28}(s/n)^{11}]^s=o(1)$. At $s/n=1/8$ the bracket is $e/32$. After trimming and ignoring any matching, at least $2s$ of these rows remain.
* **Far assignments.** If $p=s/n>1/8$, a fresh triple has odd intersection with $U$ with probability $(1-(1-2p)^3)/2+O(1/n)\ge1/4$ for all large $n$. Conditional on this, one of four allowed signings falsifies the changed assignment. Among the extra rows the expected number of failures is at least $2.5n$. A multiplicative Chernoff bound gives probability at most $\exp(-2.5n(1-0.4/2.5)^2/2)=\exp(-0.882n)$ of at most $0.4n$ failures. This beats a union bound over $2^n$ assignments. For large $n$, $n/3+\sqrt n<0.4n$.

For comparison, Note 17 used $20n$ extra rows, no matching and only needed more than $\sqrt n$ failed rows for far assignments. Its stated direct binomial estimate $\exp(-20n/16+o(n))$ beats $2^n$ too. The stronger bounds above serve the new claim.

### 4.3. Why a linear matching exists without visible labels

This step needs only positive, possibly extremely small, constant probability per row. It establishes existence. Its constants give no useful finite-size forecast.

Fix a distinguished extra row. Conditional on its three endpoints, ask that all other extra rows avoid those endpoints and all owned partner draws avoid them. Every draw avoids a fixed set of three with probability at least $1-C/n$ for an absolute constant $C$, with only $O(n)$ independent draws. Thus the event has probability bounded below by a positive constant. The endpoints now have degree exactly 17. Their only other incidences are their own 48 owned rows in total.

Condition on all owned draws as well. Each of the 96 partner slots of these rows is outside the distinguished endpoints. Partition the remaining extra row labels into 192 disjoint groups of size $\lfloor(40n-1)/192\rfloor$, ignoring leftovers. Assign two groups to each slot. Require each group to hit its assigned partner at least once. Conditional on avoidance, extra triples remain independent uniform triples on $n-3$ vertices. The per-group success probability is $1-(1-3/(n-3))^{\lfloor(40n-1)/192\rfloor}$, bounded below by a positive constant. Independence across groups suffices even for repeated partners. Every partner has degree at least 19, from its 16 owned incidences, one incoming incidence and two extra hits.

Such distinguished centers are disjoint. By linearity their expected count is $\Omega(n)$. On the preceding high-probability events the expected count times the event indicator is still $\Omega(n)$, since at most $40n$ centers can be lost on the complementary $o(1)$ event. Thus for every sufficiently large $n$ there exists a good draw with linearly many centers. At most $3\sqrt n$ of them meet any deleted row. Every unaffected center has degree sum 51. Each remaining neighbor has sum at least $17+18+18=53$, because each variable loses at most one incidence. All such centers win the very first mask round. Hence $|M|=\Theta(n)$.

### 4.4. Alterations, global decoding and the lower bound

After trimming compute $M$. Choose **any** $T\subseteq M$ of size $t=\lfloor |M|/2\rfloor$. In each chosen row change exactly one sign so that precisely two literals hold under the all-ones key. One true literal can become two by flipping a negative literal. Three can become two by flipping a positive one. Unchosen rows are untouched. Hide the key by arbitrary variable complements and permutations. These preserve every literal truth under translated assignments.

The retained CNF outside $M$ has a unique model. A change on a nonempty small $U$ falsifies the surviving positive-owner row whose partners are outside. A far change falsifies more than $0.4n$ extra rows before trimming, more than can be removed. Every retained odd equation holds at the key, and every solution of the retained equations satisfies the retained CNF. Thus the retained system has a unique solution and full column rank. Compute $M$, perform Gaussian elimination, then verify the entire original CNF. The procedure needs neither $T$ nor a supplied key.

At the key, exactly $t$ rows are exceptional. For a small change on $s$ variables, at least $2s$ unmasked private rows switch parity. At most $s$ originally exceptional rows can be repaired since they are disjoint. Hence weight is at least $t+s$. For a far change, more than $0.4n-\sqrt n$ originally false extra rows survive trimming. They were originally odd at the key and became even at the changed setting before any sign modifications. Modifying $t$ rows can subtract at most $t$ of these discrepancies. Since $t\le n/6$, $0.4n-\sqrt n-t>t$ for large $n$. This proves the minimum over **all assignments**.

Finally consider the first elimination of a small nonempty $U$. For the owner from the both-sign condition there remains at least one unmasked row per sign with both partners outside $U$. A constant falsifies the owner's literal in one of these rows, yielding a new binary clause. A signed copy of survivor $y$ can use a row avoiding $y$ since the two partner pairs are disjoint. The new triple shares its partners with an input row and differs at the owner position. Girth excludes a second input row with that pair. Hence a new short consequence must be derived if the step is certified. Section 3 gives the exponential bound. An entire key verified by clause evaluation is a different certificate.

### 4.5. A robustness consequence for the algebraic decoder

Let $A_0$ denote the retained matrix after masking $M$. The preceding construction also gives binary linear code distance at least five for $\mathrm{im}\, A_0$ once $n$ is large enough. For a nonzero difference of weight $s$ from three through $n/8$, at least $2s$ retained private rows switch parity. For one or two changed variables, pick any one of them. It has at least 14 remaining owned rows after trimming and masking. At most one can contain the other changed variable by girth, leaving at least 13 switches. For larger changes the far-assignment argument leaves at least $0.4n-\sqrt n-n/3$ switches outside $M$. All these bounds exceed four for sufficiently large $n$.

Consequently one can tolerate **two additional exceptional rows anywhere outside the mask**, even without knowing their locations, provided the target key still satisfies the modified clauses and at most two retained parity targets changed. The supports must stay unchanged. For a matrix $H_0$ with kernel $\mathrm{im}\,A_0$, look for a zero syndrome, one matching column, or a pair of columns whose XOR equals the measured syndrome. A dictionary suffices. Two different explanations of weight at most two would differ on at most four rows, contradicting the distance bound. Back-solve the corrected system and check the original modified clauses. This corollary concerns recovery. No assertion about substitution hardness is needed after additional alterations.

The implementation uses a linear remainder map from column elimination as $H_0$. Its output can have redundant coordinates. The kernel property is unchanged. Outside this promise, failure or tie-breaking never proves impossibility. The held-out experiment moves a fixed total of 16 exceptions in seven stages on each of 16 new underlying formulas. It tests recognition under controlled departures from the promise. It does not test a universal guarantee.

### 4.6. Why every matching strategy misses the featured example

A disjoint mask contains at most $\lfloor n/3\rfloor$ triples. Even perfect location information plus two outside corrections cannot cover a key with more than $\lfloor n/3\rfloor+2$ discrepancies. At $n=128$ this is 44. The exact minimum across the 50 working keys in seed 17012809 is 210. No choice of matching can bridge that gap. Even a mask with arbitrary overlaps would have to cover at least 208 positions there. If its maximum incidence on a dial were $\Delta$, then $128\Delta\ge 3\cdot208$, hence $\Delta\ge5$. This is necessary, with no sufficiency claim.

The same obstruction holds with high probability at the tested random density, even if we deliberately plant a key. Fix any distinct-variable triple supports, and independently draw each signing uniformly from the seven choices satisfied by a fixed key. At any fixed trial assignment, at least three of these seven choices have even truth count. For fully uniform signs the probability is one half. Writing $p=3/7$ or $1/2$ respectively and $u=(\lfloor n/3\rfloor+2)/m<p$, we have

$$
\Pr[\exists x:\ |e(x)|\le \lfloor n/3\rfloor+2]
\le 2^{n-mD_2(u\Vert p)},\qquad
D_2(u\Vert p)=u\log_2(u/p)+(1-u)\log_2((1-u)/(1-p)).
$$

For a fixed $x$, apply Markov to $z^{|e(x)|}$ for $0<z<1$. The probability is at most $z^{-mu}(1-p+pz)^m$. Put $z=u(1-p)/(p(1-u))$ and union-bound over $2^n$ choices of $x$. For $m=4.26n+O(1)$, the upper bounds are $2^{-0.8908n+O(1)}$ on the seven-sign model and $2^{-1.5731n+O(1)}$ on the uniform model, conservatively rounded. This already quantifies over every assignment and therefore excludes **all** choices of disjoint mask plus two outside corrections, even choices based on the signs. It says nothing against a dense affine pattern with few independent directions. Research on such patterns would require a structurally different decoder.

## 5. Polynomially bounded partial covers and a limit of that method

Let $q=\lfloor\log_2 N\rfloor$. Split on Boolean variables, propagate units and prune conflicts. Stop a branch at $q$ unassigned variables. Abort the entire procedure as OPEN if it would visit more than $n^2$ nodes. Continue deterministic unit propagation on surviving pieces. This covers all models because a unit is forced within its branch and the two settings of any pivot partition its assignments. Each piece $i$ is a cube $x_i+V_i$ of dimension $u_i\le q$ before imposing the residual clauses. Its error image is $e(x_i)+AV_i$. Keeping the actual dial coordinates accounts for the kernel as well.

If complete and nonempty, the disjoint pieces admit a direct selector of length

$$
R=\left\lceil\log_2\sum_i 2^{u_i}\right\rceil
\le \lceil\log_2(n^2N)\rceil\le\lceil3\log_2 N\rceil.
$$

Use cumulative block sizes to turn a selector into a piece and a local assignment. Extra indices can be rejected. Test every candidate against $F$. Empty complete covers prove UNSAT. The cost of discovery is included. This bounded procedure may produce OPEN. Ordinary split trees can still be exponential.

In fact no polynomial-size such **tree cover by splits and unit propagation alone** works on all members of Section 4. Otherwise impose the opposite of one forced bit on a unique-key member. Split nodes restrict to at most two children, a forced step remains forced or gives conflict, and retained leaves can be exhausted by at most $2^q$ settings each. This gives a polynomial-size tree refutation of the restriction with unit steps expanded by attaching their reason clauses. More directly, branch on each propagated unit as well, closing its opposite branch immediately on the reason clause. A binary decision tree whose leaves falsify input clauses converts to resolution with weakening by resolving the negations of the path assumptions upward. Lifting gives a polynomial-length derivation of the forced unit, contrary to Section 3. This conclusion applies to this tree mechanism. An algebraic proof or another method of constructing a cover need not simulate those trees.

## References

1. E. Ben-Sasson and A. Wigderson. [Short Proofs Are Narrow — Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf), JACM 48(2), 2001. Theorem 3.5 and Corollary 3.6.
2. K. Henshall, P. Schachte, H. Søndergaard and L. Whiting. [An Algorithm for Affine Approximation of Binary Decision Diagrams](https://cjtcs.cs.uchicago.edu/articles/CATS2009/8/contents.html), CJTCS 2010-11. The input representation there is a BDD.
3. J. Sayir. [Binary Linear Codes over the Erasure Channel](https://kc-sigproc-dev.eng.cam.ac.uk/wp-content/uploads/sites/14/2025/03/cod1.pdf), Cambridge, pp. 7–8. Known positions permit ordinary linear decoding.
4. C. Moore and J. M. Robson. [Hard Tiling Problems with Simple Tiles](https://arxiv.org/abs/math/0003039), Discrete & Computational Geometry 26, 2001. Monotone one-in-three hardness.
5. [Tighter Hard Instances for PPSZ](https://doi.org/10.4230/LIPIcs.ICALP.2017.85), ICALP 2017. Related work on unique models and limited inference, with a different algorithmic target.
6. [LockLab Note 17, technical appendix](https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md). Original definition of the substitution certificate and random construction.
