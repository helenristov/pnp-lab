# What survives between groups?

**Boolean Lock Lab • Note 21 • 15 December 2026 • Mathematical appendix for review**

The illustrated paper gives the main results. This document specifies the proposed proofs, algorithms, scope and finite checks. No priority claim is made. The constructions, code and proofs have not been independently peer reviewed.

## 1. The two questions

After identifying copies and complements of dials, suppose we have $g$ Boolean group values and $m$ positive not-all-equal (NAE) triples. A triple permits exactly the six assignments using both bits. Let $B$ be the $m$ by $g$ zero-one incidence matrix. The following system over $\mathbb F_3$ represents the rules **exactly**.

$$x\in\{0,1\}^g,\qquad Bx=\mathbf1+e,\qquad e\in\{0,1\}^m.$$

The ordinary sum of three bits must be 1 or 2. Sums 0 and 3 both vanish modulo three. Each candidate determines its own $e$. This is already a compact algebraic description. Choosing a suitable $e$ and enforcing the binary domains can still be hard. Positive linear NAE-3-SAT with four occurrences per variable is NP-complete [1]. Here *linear* means two different triples share at most one variable.

We separate two goals.

- **Exact continuation.** Preserve the effect of a partial assignment on every remaining assignment. This can support counting all keys and proving impossibility.
- **One key.** Construct a subset of candidates known to contain a key under a structural promise. Failure to find one leaves the answer OPEN. An exact solution to a restricted subproblem does not make its restriction complete.

For measuring a search cap, use $N=96m$ bits for an array of explicit triples with three 32-bit IDs. This convention concerns only these experiments. The asymptotic statements use a conventional explicit encoding. Multiple polynomially many independent searches of widths $w_i$ cost at most $\mathrm{poly}(N)2^{\max_i w_i}$ if they are actually independent. Nested guesses can instead cost $2^{\sum_i w_i}$. Each composition below accounts for this issue.

## 2. Recovering the input from signed 3-SAT

The four old tests use exactly the input hashes in `prior/residual.csv` from Note 20. New lifts use the same procedure. A group consists of 81 signed copies. Its internal 1,080 clauses force all underlying copies equal. Verify the finite step by running `python -B prior/mini.py`. It enumerates an exact split tree with unit propagation. The equal template has just the all-zero and all-one keys. The comparison of four sign templates in Note 20 is unnecessary for this particular lift.

For each underlying triple $(u,v,w)$ and $0\le i<81$, $0\le j<10$, place a clause on $u_i,v_{i+j},w_{i+2j}$ with indices modulo 81. Use three positive signs for $j<5$ and three negative signs otherwise. Complement random variables throughout, then permute variables, rows and positions. This makes $81g$ physical variables and $2160g$ clauses when the quotient is four-regular. Recovering copies gives both polarities on each triple, which is exactly NAE. Each quotient assignment extends uniquely, including after reversing the hiding map.

**Why discovery can work without labels.** Join two physical dials in a graph when a clause contains both. Each copy block is a clique. All pairs occur at most once. For two copies at cyclic distance 20 inside a block the closed common neighborhood is exactly that block. Their external neighbors within any other block are shifts with differences at most 18. Testing all adjacent pairs includes this proposal without knowing the cyclic indices. Any 81 vertices containing 1,080 distinct internal triples must be a clique by pair uniqueness.

For the rings and the 96-variable components below, each connected component of the quotient graph has more than nine vertices and degree eight. Nine mutually adjacent groups would form a whole component. A clique using multiple groups uses at most eight groups and at most ten vertices from each, since each external dial sees at most ten vertices in any other block. Such a clique has size at most 80. Thus the 81-vertex proposals in these families identify precisely the copy blocks. This argument does not rely on a heuristic search order. Complete local enumeration is polynomial in input size because 81 is fixed, with a potentially very large constant. The executable retains Note 20's tighter 512-node cap on individual searches. The actual split trees are checked by different code in `prior/check.cpp` and `prior/audit.py`.

Substitute the resulting signed maps, discard tautologies, deduplicate, require opposite triples and solve the relative sign equations by parity propagation. A component's global complement is immaterial. The group algorithms take only the resulting unordered positive triples and the number of groups. In the end-to-end tests the solver uses no source coordinates, keys or permutation hints. Each returned key is expanded and checked against all original clauses. The lift driver is for the stated class and stops on violated preconditions.

## 3. The 648-key family

### The hidden order

Write $g=3k$, $k\ge7$. Use columns with three positions each. Each column is an NAE triple. Also require the values in each lane at columns $i,i+1,i+3$ to be mixed, for every $i$. Crossing the end permutes the lanes by a fixed permutation $p$. The previous cyclic example has $k=9$ and a three-cycle at the seam. Equivalently its horizontal triples on one cycle of length $3k$ are $(i,i+1,i+3)$ and the other triples are $(i,i+k,i+2k)$.

Every pair in a column has just one common neighbor in the graph of co-occurrence, the third member. The adjacent columns at offsets $\pm1,\pm2,\pm3$ are all different for $k\ge7$, and each horizontal connection between two such columns is a matching. A horizontal pair has at least two common neighbors from its lane cycle. Hence the triples with three pairwise counts of one identify the columns. Collapse each column and retain the distinct horizontal supports.

For $k\ge9$ the adjacent columns at cyclic distance 1 are exactly those with four common neighbors in the collapsed graph. The respective counts at distances 2 and 3 are 3 and 2, except that distance 3 gives 3 for $k=9$. Try both directions from one arbitrary origin and compare the predicted triples. For $k=7,8$ test the at most $7!$ orders fixing that origin. Following the matchings between consecutive columns identifies lane labels and the closing permutation. The recognition routine verifies the entire set of triples at the end. This gives a polynomial discovery algorithm, including hidden relabelings.

### A finite matrix

Identify a column with its three-bit mask $a\in\{1,\ldots,6\}$. A state consists of the last three columns. Define a $216$ by $216$ zero-one matrix

$$T_{(a,b,c),(b,c,d)}=\prod_{j=0}^2 [\,a_j,b_j,d_j\ \text{are not all equal}\,].$$

All other entries vanish. There are 612 nonzero transitions. Let $P$ apply the closing permutation to each of three masks. The number of labeled keys is

$$Z(k,p)=\sum_s (T^k)_{s,P(s)}.$$

A key has a unique starting state at the recovered origin and exactly one walk of this kind. Conversely the first $k$ columns of a qualifying walk give a key. No division by rotations is appropriate. The program exploits the symmetry of complement and commuting lane permutations. For a three-cycle or the identity, rotation and complement act transitively on the six possible first columns, so summing 36 starts and multiplying by six suffices. For a transposition use complement only. A second implementation sums all 216 starts without the symmetry reduction. Counts have at most $3k+1$ bits. A backward reachability table produces a witness. At most $216^2$ start/current pairs are needed, independent of $k$. This bounds a dynamic programming state, not the number of independent bits in a complete key.

The counts for straight, transposed and cyclic seams are respectively $0,0,294$ at $k=7$, and $1926,486,648$ at $k=9$. The straight seven-column case also contains a Fano plane in each lane. Its seven triples would require 14 mixed pairs among seven bits, exceeding $\lfloor49/4\rfloor=12$. The same cut bound certifies the old nine-variable plane, since $24>20$. Pair uniqueness is needed for that inequality.

### Why both prior linear shortcuts fail

Four consecutive vertices in a horizontal cycle form a clique. Giving all three colors to every triple would require four different colors. For the three-cycle seam the all-exactly-one system is even inconsistent over $\mathbb F_3$. Let $S$ shift the single cycle. Write $p_0=1+S+S^3=(S-1)q(S)$, where $q(1)=1$ modulo three. Horizontal exact-one equations give $p_0 x=\mathbf1$. Therefore $(S-1)^2q(S)x=0$. Vertical equations give $(1+S^k+S^{2k})x=\mathbf1$. Their polynomial equals $(S^k-1)^2$, divisible by $(S-1)^2$. Applying $q(S)$ to the vertical equations gives zero on the left and $\mathbf1$ on the right.

**There are exponentially many keys despite the constant state bound.** Start at the masks $(1,1,6)$. Append $6,t,1,1,6$ with any $1\le t\le6$. Each of these six walks returns to the start. For a cyclic turn taking the starting state to $(4,4,3)$, `results/paths.txt` gives an exit of each length from 8 through 12. Their validity follows by the displayed bit tests. Repeat any sequence of loops, then choose the appropriate exit. The six possible initial columns give another factor of six. Thus for every $k\ge8$,

$$Z(k,\text{turn})\ge 6^{1+\lfloor(k-8)/5\rfloor}.$$

**One exchanged incidence.** For $k\ge10$ each original vertex has co-neighbor counts $1,1,2,2,3,3,4,4$ on its incident pairs. A swap affects at most six vertices and their neighbors, at most 54 vertices. Try the possible inverse exchanges, filtering by these necessary profiles and verifying every reconstructed triple. The checks use the original common vertex when two affected triples overlap. For a match, condition on the two exchanged bits. Complement symmetry leaves two possibilities. Apply the new literal values in the two modified tests, including any altered vertical tests. A changed vertical triple can use masks 0 or 7, so the state space grows to at most $8^3=512$. This counts the **changed lock**. A vanished candidate layout proves nothing. Blindly repeating this localization for $b$ unknown exchanges can cost $m^{O(b)}$, which does not give polynomial time for $b=\Theta(\log m)$.


## 4. A second reduction with independently repairable options

### Construction

Take $h\ge1$ rings with eight blocks each. Each block has 12 group variables, four each of types $A,B,C$. Thus $g=96h$ and $m=128h$. The construction is fully specified in `families.py`. In each block identify subscripts with two-bit strings. Start with the 16 triples $(A_u,B_v,C_{u\oplus v})$ and omit the four with $v=M(u)$, where $M=(0,2,3,1)$ in list notation. Both $M$ and $u\mapsto u\oplus M(u)$ are permutations. Name the three vertices of omitted triple $t$ by $A^t,B^t,C^t$. Each variable has three internal occurrences and one remaining slot.

Within a ring number blocks modulo eight. Arrange the remaining slots as follows.

- For slot 0 use $(A_i^0,B_{i+1}^0,C_{i+2}^0)$ for each block $i$. For slot 1 use $(B_i^1,A_{i+1}^1,C_{i+2}^1)$.
- For slot 2 use $(A_{r,i}^2,B_{\pi_i(r),i}^2,C_{r,i}^2)$ for ring $r$. Each $\pi_i$ is a permutation of the rings for $0\le i<4$ and the identity for $4\le i<8$.
- Slot 3 pairs neighboring blocks $i,j=i+1$ for $i=0,2,4,6$. Omit superscripts in this list. At $i=0,2$ use $(A_i,B_j,C_i)$ and $(A_j,B_i,C_j)$. At $i=4$ use $(A_i,B_j,B_i)$ and $(A_j,C_i,C_j)$. At $i=6$ use $(B_i,B_j,C_i)$ and $(A_j,A_i,C_j)$.

All outside triples partition the vertices. Pairs internal to a block in an outside triple are pairs in its omitted transversal, or pairs of the same type. No pair repeats. Every group occurs four times. The `plain` variant uses the ordinary pair pattern throughout and `first` changes just the pair starting at 4. The main family uses both changes in every ring.

### Recovering the layers

Build the graph joining all co-occurring groups. Retain an edge for block discovery if its two vertices have at least two common neighbors. Within a block the internal graph is complete tripartite minus the pairs of the four omitted triples. An internal edge has at least two common neighbors in the third type. The internal graph is connected. An edge between different blocks has just its own third member as a common neighbor. Both vertices have already spent their sole outside occurrence, so any other common neighbor would have to be internal to both blocks. This proves that the components of the retained graph are precisely the blocks.

Retain for linear elimination the triples meeting **one or three** blocks. Their components, with the block edges, are the original rings. The two-block rules are held back for later checks. No slot IDs, types or original orientations are supplied.

### Local equations and why one global attempt fails

Set the target $Bx=\mathbf1$ over $\mathbb F_3$ on the selected rows. Only accept binary coordinates. The internal matrix of a single block has rank ten, checked in `check.localrank` by ordinary elimination. Its reduced rows in `results/checks.txt` express all four entries of each type by the same value. The homogeneous solutions are exactly the type-constant vectors with sum zero, since they already give a two-dimensional kernel. A particular solution selects all $A$ entries. Hence the inhomogeneous solutions are type-constant with $a_i+b_i+c_i=1$.

Slots 0 and 1 now imply $a_i-b_i=a_{i+1}-b_{i+1}$. Substitute into either equation to obtain

$$b_i+b_{i+1}-2b_{i+2}=0\pmod3.$$

The successive differences of the $b_i$ are constant. Eight is coprime to three, so cyclicity forces all differences to vanish. All eight blocks therefore have common values $(a,b,c)$ with $a+b+c=1$. Additional retained slot-2 triples are already satisfied. Each ring has exactly two ternary free coordinates. They are actual variables required to be bits. At most **four** settings need testing and exactly **three** survive, corresponding to choosing a type.

Two failures of a global equation test can be proved.

1. For $Bx=\mathbf1$ on all rows the first changed pair imposes $b=c$ and the second $a=b$. Their common value would satisfy $3a=1$ in $\mathbb F_3$, impossible. Each ring contains its own inconsistent subsystem, so at least $h$ rows of an all-one target must change in any solution. Counting an exception's position as free would hide a potentially exponential search.
2. For the old three-color test $Bx=0$ the same difference argument applies. The first changed pair forces $b=c$, whence $a=b=c$. This leaves monochromatic triples inside each ring. A rainbow solution is impossible.

### Local repairs and cross-ring compatibility

For any of the three one-type options, an ordinary triple contains one selected group. A changed pair either already works or has counts zero and two. In the latter case flip any of the three vertices of the zero row. Its other three rows are internal and move from one to two selected vertices, still valid. No flip touches a cross-ring triple. Different broken pairs have disjoint blocks. The algorithm simply tests the three possible flips at a bad triple against all its occurrences and requires disjoint affected rows. Excluding interface variables is sufficient. In particular choosing $A$ or $C$ needs exactly one repair per ring.

For an inter-ring triple $(A_i,B_j,C_i)$ with one-type choices on the two rings, the rule holds exactly when the two rings agree on whether their chosen type is $B$. Each nonempty connection has this same compatibility table, up to independent permutations of option labels.

| Left / right | A | B | C |
| --- | ---: | ---: | ---: |
| A | 1 | 0 | 1 |
| B | 0 | 1 | 0 |
| C | 1 | 0 | 1 |

Retain options with at least two partners in each neighboring table, then explicitly verify every retained cross-product pair. A ring with no neighbor can use any option. Now any independent choice of the retained options works. This is a constructive existence argument. Each ring has at least two types with three repairs each. These six different local assignments remain distinct on expansion. Their full product contains at least $6^h$ distinct keys. The script `check.check_wide` verifies all six alternatives per ring on each of the four end-to-end examples by projecting to every individual triple. It never enumerates the global product.

The working bound is four candidate settings per ring plus at most nine option pairs per neighboring ring pair, with polynomial verification and assembly costs. The global number of free coordinates before compatibility is $2h$. **They are never enumerated together.** No claim is made that the product covers every key. Even a proof of many keys need not help count them all.

## 5. Preserving a logarithmic limit in the presence of exceptions

Suppose the first local reduction yields finite lists $D_i$ of size at most $b$ and binary compatibility tables between the lists. A table is ordinary if it permits all pairs or if there are nonconstant bit labels on both lists such that the allowed pairs have a fixed XOR. These two classes are a special case of the equivalence-class relations studied in [4]. A nontrivial ordinary table determines a unique unordered partition of each side, by identical row or column patterns. Normalizing the first label to zero removes the swap ambiguity. A vertex must use the same partition at every incident nontrivial table.

Let $\tau$ be the minimum number of components whose deletion leaves only ordinary tables with consistent partitions. No greedy optimality assumption is needed.

**Proposed bound.** Collect disjoint obstructions. A nonordinary edge gives its two endpoints. Two incident ordinary edges that induce different partitions give three vertices. Delete every vertex in each collected obstruction. Continue until none is left. The implementation handles bad edges first and tests local partitions on the remaining graph. Deleting more vertices cannot introduce a new bad edge or a partition disagreement. Every successful deletion set hits each collected obstruction. If $d$ vertices were collected, then

$$\tau\le d\le 3\tau.$$

Try the $\prod_{i\in D}|D_i|\le b^d$ choices on the collected set $D$. Test edges within it and restrict the allowed options in each neighboring list. Propagate the fixed XOR offsets in every remaining nontrivial component. Reject incompatible cycles. Try the two possible orientations per component independently, multiplying the numbers of compatible options at its vertices and adding the two products. Isolated vertices contribute their remaining list sizes. Summing across the guesses gives the exact number of **listed option tuples**. Different tuples can describe the same original key in a general implementation. An empty list or a zero count is insufficient for UNSAT without a completeness proof for the lists.

If the largest local enumeration has $a$ free bits, constructing its individual lists costs $\mathrm{poly}(N)2^a$ across polynomially many components. Building pair tables can cost $\mathrm{poly}(N)b^2$. With the lists and tables reused, a sufficient time bound is

$$T(N)\le \mathrm{poly}(N)\big(2^a+b^2+b^{3\tau}\big).$$

Thus $a=O(\log N)$, polynomial $b$, and $\tau\log_2\max(2,b)=O(\log N)$ suffice **for this restricted search**. The bound includes discovering the exceptional vertices. Testing every subset of $\log N$ vertices would generally be too expensive. This approach is related to SAT backdoors [5]. The deletion parameter is for the concrete tables built here. A better choice of initial options may change it.

The executable retains a local cap of $\min(12,\lfloor\log_2(96m)\rfloor)$ free bits and an exceptional product cap of $96m$. If it cannot finish, one further method scores each local option by the number of neighboring lists with a partner and breaks ties by total partners. Choose the best at each component and strictly decrease the number of violated NAE triples by single flips. Each move removes at least one violation. Given a complete seed, search a Hamming ball of radius $r=\lfloor\log_3(96m)\rfloor$. Any nearby key must change a variable of the currently violated triple. Branch on those at most three possibilities, never undoing a committed choice along one branch. Disjoint violations need distinct flips. By induction this search is complete **inside the ball**, with at most $(3^{r+1}-1)/2$ nodes. Here this is one additional search, run only after the other passes. When a component has no local assignment the procedure lacks a seed. The separate random-start comparison is not silently credited to the algebraic method.


## 6. A limit on representations preserving every continuation

The following is a proposed separation for the same family in Section 4. It adapts a familiar method using expansion and distinct residual functions [6]. It applies to a particular kind of exact representation. It is compatible with the short formula itself and with the polynomial one-key procedure.

### A restriction to a graph

Keep only $A^t,B^t$ for $t=0,1,2$ in blocks 0 through 3 of each ring as active Boolean variables. Set all $C$ variables to zero and all other $A,B$ to one, except $B_4^3=0$ in each ring. Both changed pairs are now mixed. The internal triples touching the exceptional zero are mixed since they contain a fixed one of type $A$ and a zero of type $C$. Other triples either hold automatically or require the disjunction of an active $A$ and an active $B$. Thus the restricted predicate is exactly a monotone graph CNF with maximum degree four. Each active block contains $K_{3,3}$ minus a perfect matching, a connected six-cycle. Slot 0 connects the four active blocks of each ring into a connected subgraph. Slot 2 supplies the edges corresponding to the four permutations between rings.

### Balanced cuts

Pick one active vertex in each ring as an anchor. For all sufficiently large $h$ there are permutations such that for every set $S$ of between $h/3$ and $2h/3$ rings, at least one $\pi_j$ sends more than $h/32$ elements of $S$ outside $S$.

To prove existence, sample four permutations independently and uniformly. For a fixed set of size $s$ the chance that one permutation sends at most $h/32$ elements outside is

$$\frac{\sum_{t=0}^{\lfloor h/32\rfloor}\binom{s}{t}\binom{h-s}{t}}{\binom{h}{s}}
\le (h+1)^2 2^{h(2H(1/32)-H(1/3))},$$

where $H(p)=-p\log_2 p-(1-p)\log_2(1-p)$. The numerator bound uses each binomial coefficient at most $\binom{h}{t}\le2^{hH(t/h)}$. The denominator is at least $2^{hH(s/h)}/(h+1)$ by taking the largest term of the binomial distribution with parameter $s/h$. Taking the fourth power and a union bound over at most $2^h$ sets gives an exponentially small failure probability, since $1+8H(1/32)-4H(1/3)<-1$. This proves existence. The measured finite examples are not asserted to have this expansion.

For any variable cut balancing the anchors, let $S$ be its left-hand anchor set and let $u$ rings be split on their active variables. Each split ring gives one distinct internal crossing edge by connectivity. From the favorable permutation take its edges directed from $S$ to the complement. Their endpoints lie in disjoint rings for different selected edges. Losing those that touch split rings discards at most $u$. Hence there are more than $h/32$ crossing edges in total. Greedily choose a crossing edge and discard all crossing edges incident to a neighbor of either endpoint. At degree four at most $2\cdot4^2=32$ edges disappear per step, including the chosen edge. This gives an induced matching of size $t>h/1024$.

### Rank and scope

Fix all remaining active variables outside the matching to one. What remains is $\bigwedge_{i=1}^t (a_i\lor b_i)$, with one endpoint per side. Its matrix of truth values, indexed by the two assignments, is

$$\begin{pmatrix}0&1\\1&1\end{pmatrix}^{\otimes t}.$$

It has rank $2^t$ over every field, by invertibility of the two-by-two factor. Restrictions give submatrices of the original cut matrix. Thus the original rank is at least $2^t$. Every variable order has a prefix balancing the anchors. Every binary tree with variables at its leaves also has a balanced edge, by descending a child containing more than two thirds of the anchors until neither child does. One child then has at least a third.

Consequences for these permutations include the following.

- A deterministic prefix message that answers **every** suffix query needs at least $2^t$ states at such a cut, even after discarding infeasible prefixes. The matching rows all have accepting continuations.
- A sum of separated products $\sum_{j=1}^D f_j(x_L)g_j(x_R)$ representing the whole key indicator at such a cut needs $D\ge2^t$. This rules out a polynomial bond dimension for exact tree tensor networks with individual group variables as leaves on this family.

These conclusions refer to passing all continuation information across the cut. They do not cover arbitrary circuits, preprocessing into new coordinates, scalar counting by other means, or finding one key. The bound is asymptotic, with a small constant. The particular 32-ring experiment is evidence for the algorithm, not numerical evidence for the asymptotic lower bound.

## 7. Evidence and boundary of the claim

Read `README.md` for seeds, input provenance and commands. No timings against Unified or external solvers were measured. The experiments overlap. Counts from different panels must not be added as if they were independent draws.

- The twelve full 3-SAT lifts have nine checked SAT witnesses and three UNSAT decisions. The 90 ring counts agree with a second, unsymmetrized transfer computation. The small cases up through 30 groups also have direct enumeration. The 68 product tests include repeated permutations, alternative row patterns and larger group-only cases.
- The first 96 single exchanges preserve a previously known key and informed the correction rules. Coverage rose from 22 to 96. In the new 132-case panel, the structural passes solved all 36 changed rings and 67 of 96 changed block systems. The remaining 29 had keys. Eleven had zero compatible option tuples and 18 exceeded the product cap. Local descent from an algebraically selected center closed all 29 after this result was examined.
- We then kept the rule fixed for 120 further examples, with 768 or 3,072 group variables. Exact structure and compatibility gave 41 keys. Center selection and descent added 48. None of the extra hits required a positive-radius branch. The 31 failures lacked a complete center. The first failing component exceeded the local nullity budget in 20 cases, had a consistent field system with no Boolean point in eight, and an inconsistent system in three. A generator-informed reference found a checked key for every input.
- A separate panel of 144 degree-preserving randomized controls produced no decisions from this algebraic procedure. A random starting point followed by the same descent and radius test produced 121 keys. The independent reference produced 144. Those sizes differ from the structured panel. This comparison measures dependence on the starting point within each panel. It offers no general solver ranking.

A universal argument would need a polynomial-time way to retain a key whenever one exists and to settle impossible inputs as well. A useful next experiment is to identify a small set of unreliable **equations before** the local systems are solved. The obstruction packing in Section 5 starts only after local lists are available.

## Sources and prior work

1. A. Darmann and J. Döcker, [On a simple hard variant of Not-All-Equal 3-Sat](https://doi.org/10.1016/j.tcs.2020.02.010), *Theoretical Computer Science* 815 (2020), 147–152. See also [the longer preprint, Theorem 2](https://arxiv.org/pdf/1908.04198). NP-completeness of the starting class.
2. R. P. Stanley, [Enumerative Combinatorics, volume 1](https://www.ms.uky.edu/~sohum/putnam/enu_comb_stanley.pdf), section 4.7. Transfer matrices and walk counts.
3. D. E. Knuth, [Dancing Links](https://arxiv.org/abs/cs/0011047). Exact cover as a zero-one incidence problem. Our restricted equation solver uses modular elimination.
4. A. A. Bulatov and D. Marx, [The Complexity of Global Cardinality Constraints](https://lmcs.episciences.org/1025/pdf), *Logical Methods in Computer Science* 6 (2010). Thick mappings and equivalence classes.
5. S. Gaspers and S. Szeider, [Backdoors to Satisfaction](https://arxiv.org/abs/1110.6387). Searching a small set to reach a tractable class.
6. S. Bova and F. Slivovsky, [On Compiling Structured CNFs to OBDDs](https://doi.org/10.1007/s00224-016-9715-z), *Theory of Computing Systems* 61 (2017), 637–655. Expansion and distinct residual functions.
7. [Cornell CS 4820 course notes on maximum cut](https://www.cs.cornell.edu/courses/cs4820/2014sp/notes/reduction-maxcut.pdf). Triangle representation of NAE.
8. Boolean Lock Lab, Note 20, *Finding hidden groups of dials*. Initial signed-copy lemma, lifts, 27-group witnesses and three-color test. The required source and original reference hashes are included in `prior/`.

