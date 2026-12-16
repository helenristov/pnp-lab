# Finding groups of dials when the usual clues disappear

**Boolean Lock Lab · Research Note 20 · 15 December 2026 · Draft for review**

This appendix contains the proposed arguments and the finite checks on which they depend. No priority claim is made. The constructions are new experiments within LockLab. The underlying methods of finite geometry, equivalence reasoning, exact search, independent supports and linear algebra have substantial prior literature. The result does not settle P versus NP.

## 1. Exactly what is hidden?

A strict triple is a disjunction of signed literals on three distinct variables. A key satisfies every triple. Call two dials linked when every key gives their XOR the same value. On a satisfiable formula with no constant dials this equivalence relation partitions the dials into signed groups. A group can be represented by a single bit. Several groups can still constrain one another. On an impossible input we report the contradiction, with no claim about a partition of models.

Let $n$ count dials, $m$ count clauses and $N$ be the bit length of an explicit input. Dials are numbered densely. For the experimental enumeration threshold we use $N=96m$, the number of bits in the packed signed 32-bit triples, excluding headers. The asymptotic proofs use ordinary variable-length encodings.

Note 19 found its core by a gap in occurrence counts and solved the core's odd equations using uniqueness. We change the construction. The families here have no degrees that separate two types of dials. Every variable occurs equally often in both signs and has the same degree as all other variables of its formula. Every pair lies in at most one triple, exactly one in the dense family. Every dial of every satisfiable main example can take both values. There is no fixed part to guess. The solver knows to look for small sets of 81 dials and knows how to propose candidates. It receives only the variable count and signed triples. It is given no partition, coordinate system, clause types, target answers or hiding map.

Write $A$ for the binary incidence matrix and $b_j=1+\#\{\text{negatives in row }j\}\pmod 2$. Then the exception vector is $e(x)=Ax+b$ in $\mathbb F_2$. The matching tests preserve each position in the list of supports and each sign product, hence $(A,b)$. The new method uses which literal carries which sign. The all-odd equations are neither assumed nor needed.

### The local inference

For a chosen set $W$ of at most 81 variables, enumerate all models of the clauses internal to $W$, or restrict to an explicitly recorded subset of those clauses. With local models $y^1,\ldots,y^p$ and $p>0$, use the signatures

$$
s_i=(y_i^j+y_i^1)_{j=1}^{p}.
$$

If $s_i=s_l$, then infer $x_i+x_l=y_i^1+y_l^1$. Every global model restricts to a local model. Thus the inference is sound even if many local models have no global extension. Zero local models refute the formula. A budget overrun proves nothing. Unite inferred classes with an XOR offset. Inconsistent offsets around a cycle refute the formula. Two reduced clauses $(a\lor b)$ and $(\neg a\lor\neg b)$ also give $a=\neg b$. Here $a,b$ can be signed representatives. The proof record identifies both rows.

After substitution, complementary pairs make whole clauses true. If every clause disappears, all $2^r$ assignments to the remaining $r$ representatives work. Otherwise check the residual constraints. Exhaustion of an exact quotient certifies UNSAT if no assignment survives. The implementation stops with OPEN on a nontrivial quotient above its cap. The procedure never infers a relation from a sample of keys.

**What this costs.** Complete enumeration on a fixed 81-variable set is expensive in the worst case but independent of $n$. Finding those sets is part of the proof. Below, the dense family has at most $\binom n5$ candidate starts, the sparse family has $O(n)$ adjacent pairs, and each check can use a fixed truth table or a complete bounded-size tree. With indexing, closure and checking cost a constant per candidate apart from the cost of labels. A slower polynomial scan suffices too. The finite implementation uses much smaller caps. The guarantee for the full procedure and the observed performance of those caps are distinct claims.

## 2. A finite 81-dial lemma

Use the points of $\mathbb F_3^4$, numbered 0 to 80 in little-endian ternary coordinates. A pair of distinct points $u,v$ determines exactly one triple with third point $-u-v$. These are the lines of the affine space. There are $81\cdot80/6=1080$ triples and 40 directions. The DIMACS files use these numbers plus one.

The four signed templates in `examples` have the following relations. Write $p$ for point zero and $q$ for the shared bit of the other 80. In the table a row describes the relation after eliminating those 79 extra copies.

| Template | Relation | Possible $(p,q)$ |
| --- | --- | --- |
| free | independent | 00, 01, 10, 11 |
| equal | $p=q$ | 00, 11 |
| opposite | $p=1-q$ | 01, 10 |
| conflict | inconsistent | none |

**Explicit construction.** Pair up the 40 directions and give the two members opposite polarity $\delta\in\{+1,-1\}$. For each pair choose a common linear functional nonzero on both directions. On each line in these directions exactly one point has functional value one. Give its occurrence sign $\delta$ and the other two sign $-\delta$. Each point has opposite signs in the two directions, so it has 20 occurrences of each sign. The line sign product is constant per direction. The origin is never the marked point, so its two companions have opposite signs. The concrete choices are in `template.py`, using the fixed Python random seed 20, and are frozen as `examples/free.cnf`. No assumption about the probability of success for other seeds is used.

The following changes use point indices starting at zero. Each step flips two literal signs of a row. To make the equal version, flip the listed two points in each of three triples.

| Triple | Point indices to flip | New signs in triple order |
| --- | --- | --- |
| 0, 39, 78 | 0, 39 | + − − |
| 0, 12, 24 | 0, 12 | − + + |
| 12, 39, 66 | 12, 39 | − + − |

To make the opposite version, instead use the following three changes.

| Triple | Point indices to flip | New signs in triple order |
| --- | --- | --- |
| 0, 13, 26 | 0, 26 | − − − |
| 0, 52, 68 | 0, 68 | + + + |
| 26, 29, 68 | 26, 68 | + − − |

Use both sets for conflict. Each involved variable flips one positive and one negative occurrence per change set. Products on every line are unchanged. Translating a template in the 81-point space preserves its sign products because translations preserve direction. This moves the distinguished point without revealing it in $(A,b)$.

**Computer-assisted finite step.** Delete the six displayed rows. The common 1,074-row file has SHA-256 `ea0d45548d33263c4f12dbbd578b7dbe7d72bfe9825bacbc2464d47b4632edfe`. Its four models are exactly $(p,q,\ldots,q)$ for arbitrary bits $p,q$. Run `python -B mini.py` to verify this part with only the Python standard library. The checker applies forced units, rejects a falsified row, verifies every fully assigned leaf and otherwise tries both values of an unset variable. An induction on the number of unset variables proves exhaustiveness. In the common file the recursion visited 47 nodes. It visits 43 for each complete template. This small finite lemma relies on the recorded calculation. Its input can also be checked by an independent exact SAT counter.

The first two changes above leave $p\lor\neg q$ and $\neg p\lor q$. The next pair of changes in the other table leaves $\neg p\lor\neg q$ and $p\lor q$. Each third change is tautological after identification. The unchanged versions of the relevant rows also pass under any of the four pairs. This proves the table given the finite check.

**Full rank.** Any nonzero binary kernel vector on these 81 points has some marked point with value one. Each of the 40 lines through it must contain one other one and one zero. The vector has 41 ones and 40 zeros. The zeros would be closed under completing any pair to a line, impossible because the other 39 zeros through a given zero cannot be partitioned into pairs. Therefore the incidence matrix has full column rank. Any union covering all variables with such patches has full column rank by restriction. This applies to the two families and the reduction below. Consequently different keys have distinct exception vectors. If $r$ independent signed groups are unrestricted, the affine dimension of the exception image is exactly $r$.

## 3. A dense family with no distinguishing pair counts

**Proposition for review.** At $n=81^h$, $h\ge1$, a family exists with each pair used exactly once, every variable occurring $(n-1)/4$ times per sign and exactly $h+1$ independent Boolean choices. The groups can be discovered from signed clauses in polynomial time. Matched changes yield $h$ choices, two disjoint key sets with $h$ choices each, or an impossible formula, all at the same ordered $(A,b)$.

Take the affine space $\mathbb F_{81}^h$. As a space over $\mathbb F_3$ it has dimension $4h$. In each affine line over $\mathbb F_{81}$ place one of the 81-point templates, using a fixed affine coordinate map to the field and its four coordinates over $\mathbb F_3$. Every pair appears in exactly one such line and in exactly one ternary triple of that line. Every resulting triple is a line over $\mathbb F_3$, so these exhaust the ternary lines. Variable degrees and polarity counts follow by summing contributions of the lines through each point.

Choose nested affine spaces $V_0\subset V_1\subset\cdots\subset V_h$ of respective dimensions $0,1,\ldots,h$ over $\mathbb F_{81}$. Let $G_0=V_0$ and $G_i=V_i\setminus V_{i-1}$ for $i\ge1$. In a field line whose smallest containing space is $V_i$, either all points are in $G_i$ or exactly one is in $V_{i-1}$. In the first case choose equal. In the second case translate free to make the exceptional point its distinguished dial. Every pair within $G_i$ now agrees, since its line forces agreement. Conversely each assignment constant on each group satisfies every line. Thus

$$
|G_0|=1,\qquad |G_i|=80\cdot81^{i-1},\qquad r=h+1=1+\log_{81}n,\qquad |K|=2^r.
$$

Replacing the free template on $V_1$ by equal or opposite merges the two innermost groups with different offsets. There is no other restriction on those two bits. For $h=1$ the conflict patch is impossible. For $h\ge2$, one can simply use that patch or use contradictory links in distinct lines. For the implemented $h=2$ example we use two parallel lines meeting $V_1$ at different points of $G_1$, one equal and one opposite. $G_1$ stays linked by $V_1$. The outer 6,480 points stay connected by all the other lines. In particular, for a pair on a modified line one can use any outer point off that line as an intermediate vertex. Thus the two new requirements contradict each other. Every individual generating line in this example is satisfiable.

Changing the flag moves the groups. The line coordinates are held fixed up to translations within each line. The direction-wise sign product therefore persists. Arbitrary common variable complements, renamings and permutations of rows and slots preserve the comparison.

**Discovery without the coordinates.** Start with any five dials. Repeatedly complete all pairs using the unique third variable in the input, stopping when the set exceeds 81 elements or becomes closed. Inclusion in the affine span is immediate. After translating one starting point to zero, closure contains negatives and therefore sums, so it is precisely the affine span. Every generating line over $\mathbb F_{81}$ is an affine four-dimensional flat over $\mathbb F_3$, hence appears from some five seeds. Other four-dimensional flats can also appear. Every valid local inference is sound and every required template will be tested by the full algorithm. The enumeration of starts and all local work are polynomial. The finite code samples seeds, then exploits reduced binary clauses. It never relies on recognizing which particular flat the generator used.

**Scale caveat.** There are $n(n-1)/6$ input rows, already quadratic in $n$. Observed results at $h=1,2$ do not establish the asymptotic statement, which rests on the construction and finite lemma.

## 4. A linear-size construction and an information bound

Take $T\ge2$ tiles indexed modulo $T$. Each contains an 81 by 81 array of physical dials $d_{i,j,l}$ with $0\le j,l\le80$. For each tile use the equal template down each of its 81 columns. Row $j$ of tile $i$ gets the 80 dials with $1\le l\le80$ and a distinguished dial in position zero. That distinguished dial is

$$
d_{\,i+\lfloor j/2\rfloor,\,j,\,0}.
$$

For a fixed $j$ the shift of tile indices is bijective. Every variable therefore belongs to one row and one column. The two families each partition the variable set. A row and column intersect in at most one variable. Every occurring pair occurs once and each dial has exactly 40 occurrences of either sign. The sizes are

$$n=6561T,\qquad m=162\cdot1080T=174960T.$$

The 80 non-distinguished dials of each row agree. The 80 full columns link them over the tile. Call their common bit $U_i$. Column zero has common bit $V_i$. A row in free mode imposes nothing on its distinguished dial. An equal or opposite row joins $U_i$ to $V_{i+\lfloor j/2\rfloor}$ with offset zero or one.

Join $U_i$ to $V_i$ with row zero. Join $U_i$ to $V_{i+1}$ with row two except at $k=1+\lfloor\log_2 T\rfloor$ distinct cuts around the ring. All other rows are free. Use offsets given by differences of arbitrarily chosen phases on the $2T$ vertices. The retained graph has exactly $k$ components. Each has exactly two orientations. No untouched row can further constrain them. Thus

$$r=k,\qquad |K|=2^k\le2T,\qquad r=O(\log N).$$

A shift of the cuts changes the groups when the cut set is not invariant. Changing the phase of one vertex reverses all incident link offsets and produces a disjoint key set, even at the same partition. Making rows zero and one of tile zero demand opposite offsets on the same edge gives an impossible lock. All its separate templates are satisfiable. Making every row free leaves $2T$ bits and $2^{2T}$ keys. All these formulas have identical ordered parity summaries. In the last case a single key is still easy. The number of choices required to list **every** key need not control the difficulty of finding **one**.

**Finding the patches.** Consider the simple bipartite graph of row patches and column patches. Each physical dial is one edge. Two dials share a clause exactly when their edges share an endpoint. This is the line graph. In the line graph the closed common neighborhood of two adjacent vertices consists exactly of the 81 edges at their shared endpoint. A third edge meeting both at their other endpoints would close a triangle, impossible in a bipartite graph. Hence checking adjacent pairs reveals all patches. The degree is fixed at 160. Complete local checks and signed component merging take polynomial time, with no cut locations supplied. The raw graph exposes local neighborhoods, even though it does not specify the logical joins.

**Exponential ambiguity at a fixed summary.** Keep the cuts fixed. There are $2^{2T}$ assignments of phases. Two encode the same edge offsets exactly when their difference is constant on each of the $k$ connected components. Therefore there are $2^{2T-k}$ offset patterns with pairwise disjoint sets of keys. One generator seeing only the shared summary and up to $t$ further bits of information, with up to $L$ explicit key proposals per transcript, can cover the whole family only if

$$L\,2^t\ge 2^{\,2T-k}.$$

This follows by counting transcripts and using disjointness. Full column rank gives the same statement for explicit exception masks. This is a lower bound on the information reaching this restricted generator. A solver reading the signed input has the information available. At $T=32$ the bound is 58 bits for one guaranteed explicit proposal, even though just six free bits parameterize the keys once the offsets have been discovered.

## 5. Why the same occurrence statistics can encode NP-complete search

**Proposed reduction.** Consider strict 3-SAT in which every dial occurs 40 times positively and 40 negatively, two different clauses share at most one variable and the binary incidence matrix has full column rank. This decision class is NP-complete. The proof uses the published NP-completeness of positive linear not-all-equal 3-SAT with exactly four occurrences per variable [1] and the finite 81-dial lemma.

Take such a not-all-equal instance on $s$ variables. Each triple requires both bit values to occur. Replace each source variable $u$ by an equal patch of 81 dials $u_i$ indexed modulo 81. For each source triple $(u,v,w)$ include the following rows for all $i$ and $0\le j\le9$,

$$
(\sigma_j u_i \ \lor\ \sigma_j v_{i+j} \ \lor\ \sigma_j w_{i+2j}),
\qquad
\sigma_j=\begin{cases}+&j<5,\\-&j\ge5.\end{cases}
$$

A minus denotes literal negation. After substituting the copies the two kinds of clauses require at least one 1 and at least one 0. Every source key extends uniquely, and every lifted key projects to one source key. This is a parsimonious reduction. Each source occurrence contributes five appearances of each sign per copy, giving $20+4\cdot5=40$. For each of the three pairs of columns the offsets are either $j$ or $2j$ up to sign. The ten offsets are distinct modulo 81. The original pair uniqueness prevents duplication across source triples. Internal pairs occur in their own patch only. The internal patches alone have full binary column rank, so adding rows keeps it. The blowup is constant per variable and clause. SAT is in NP by direct verification.

**Even the intended groups can be located efficiently.** The 81 copies of a variable form a clique. Their neighbors within any other block occupy at most ten offsets in a length-10 progression of step $\pm1$ or $\pm2$ modulo 81. Two copies at distance 20 cyclically have disjoint external neighborhoods, as the absolute differences of these offsets are at most 18. Their closed common neighborhood is exactly their own block. Testing adjacent pairs finds every intended block. There is no need to know the cyclic indices. Extra proposals are checked logically. Providing all the copy links up front still leaves the source decision problem.

These conditions match the sparse family's separate sign counts, total density, pair uniqueness and full rank. They do not match every feature of its incidence graph, and no claim of NP-completeness for the ring construction or the dense affine geometry is being made. This reduction establishes a barrier to inferring tractability from those statistics alone. NP-completeness is compatible with P = NP.

## 6. Trying to solve the quotient

On each of the four residual tests the recovered partition was exactly the 81-copy partition up to orientation. On every satisfiable source, independent complete counting additionally verified that no pair of distinct remaining variables has a constant XOR. Thus on these examples further pair merging cannot make progress.

The ordinary solver exhausts a nontrivial quotient at $r\le\lfloor\log_2(96m)\rfloor$. As a separate one-key test, look for an orientation of the groups in which each nontrivial remaining triple is entirely positive or entirely negative. The signs within a row specify pairwise XOR requirements on these orientation choices. A signed union structure resolves them or reports failure of this sufficient test. In a compatible orientation ask for a coloring $c_i\in\mathbb F_3$ with all three colors on every triple.

$$c_i+c_j+c_k=0\pmod 3.$$

The equation permits exactly a monochromatic triple or three different colors. Subtract a common color per connected component by fixing one representative to zero. This preserves both conditions. Use elimination to find the nullity $d$ after fixing those shifts. Test every one of $3^d$ candidates if $3^d\le96m$. Discard every one containing a monochromatic row. For a survivor assign Boolean true to color zero and false to the other two colors. Undo the orientations and check every original row. This handles any all-positive or all-negative triple because both Boolean values occur. A missing coloring proves no Boolean impossibility.

| Source | Bits after merging | Exact key count | After color shifts | Rainbow candidates | Decision from coloring |
| --- | ---: | ---: | ---: | ---: | --- |
| Nine points of the affine plane over three elements | 9 | 0 | $d=2$ | 0 of 9 | OPEN |
| Three parts of four | 12 | 90 | $d=1$ | 2 of 3 | SAT |
| Three parts of nine | 27 | 13,470 | $d=2$ | 2 of 9 | SAT |
| Cyclic system | 27 | 648 | $d=0$ | 0 of 1 | OPEN |

In the three-part examples put the parts in disjoint index ranges. At size four include $(i,j,i+j)$ modulo four. At size nine include $(i,i+j,i+2j)$ modulo nine for all $i$ and $j=0,1,2,3$. The cyclic instance includes $(i,i+1,i+3)$ modulo 27 for all $i$ and $(i,i+9,i+18)$ for $i=0,\ldots,8$. The pair differences in the first orbit include 1, 2 and 3, so four consecutive vertices form a clique. A three-color assignment giving three colors to every triple must color those four vertices distinctly, impossible. This provides a mathematical explanation of failure on a solvable input. Both 27-group cases have the same size and degrees but different supports. Their parity summaries are not claimed to match.

**A possible next step.** For a two-color not-all-equal problem, use spins $z_i\in\{-1,1\}\subset\mathbb F_3$. A triple has both signs exactly when its sum is nonzero modulo three. With $B$ the source incidence matrix, the exact target is

$$
z_i\ne0\ \text{for every }i,\qquad (Bz)_j\ne0\ \text{for every }j.
$$

Equivalently seek a vector of full support in the linear space $\{(z,Bz):z\in\mathbb F_3^s\}$. Ordinary elimination only supplies a basis. The joint nonzero condition is the obstacle. A uniform polynomial-time algorithm for it on the matrices in [1] would imply P = NP. A more limited research question is whether small exceptions to a three-color description can be located without choosing their positions by exhaustive search.

## 7. Scope and relation to previous work

- The result is a proof argument for specific constructions, conditional on the reproducible finite lemma. It removes the visible high-degree pinned core in Note 19. The geometry and fixed-size local witnesses provide a different form of recognizable structure. The argument does not extend the earlier exponential resolution claim. These local equalities have bounded-size proofs.
- The distinction between definability and model counting is established in the literature [2,3]. Here the local test is exact on selected subformulas and restricted to equality or complementation. The group representatives need not be a minimum independent support.
- A possible alternative was balanced polynomial extraction [4]. In these strict linear triples each highest-degree monomial has a unique support, and each pair monomial does too. For nonnegative weights on the original rows, the absolute cubic coefficients already sum to the weights. Every positive weight also contributes uncancelled quadratic terms. Thus the balanced criterion in [4] cannot select a nonempty original subformula here. This observation does not rule out earlier transformations or other representations.
- The affine geometry supplies a familiar Steiner triple system [5]. The sign changes, matching tests, extraction procedures and proposed restricted constructions are presented for review. No claim of priority or independent peer review is made.

## References

1. A. Darmann and J. Döcker, [On a simple hard variant of Not-All-Equal 3-Sat](https://doi.org/10.1016/j.tcs.2020.02.010), *Theoretical Computer Science* 815 (2020), 147–152. See also [the longer preprint, Theorem 2](https://arxiv.org/abs/1908.04198).
2. J.-M. Lagniez, E. Lonca and P. Marquis, [Improving Model Counting by Leveraging Definability](https://ijcai.org/proceedings/2016/112), IJCAI 2016, 751–756.
3. A. Biere, M. Järvisalo and B. Kiesl, [Preprocessing in SAT Solving](https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf), *Handbook of Satisfiability*, 2nd ed., ch. 9, 2021.
4. J. P. Warners and H. van Maaren, [A two-phase algorithm for solving a class of hard satisfiability problems](https://ir.cwi.nl/pub/93/0093D.pdf), *Operations Research Letters* 23 (1998), 81–88, especially sections 3–4.
5. D. Donovan, A. Khodkar and A. Penfold Street, [Affine geometries over GF[3] and their minimal defining sets](https://people.smp.uq.edu.au/DianeDonovan/research/defin-AG3.pdf). Background on affine Steiner triple systems.
6. LockLab, [Note 19, mathematical appendix](https://github.com/helenristov/pnp-lab/blob/01c488b3d387ba25fc9de4dd76fb64e542f741ae/experiments/overlapping/THEORY.md), sections 4–5. The earlier construction and its proof model.

