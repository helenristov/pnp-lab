# Which equations should wait?

**Boolean Lock Lab · Note 22 · Proof index and mathematical appendix · 15 December 2026**

This research draft contains proposed arguments, finite checks and counterexamples. It has not had independent mathematical review. The statements concern the specified methods and constructions. No claim of priority is made.

## 1. Three meanings of unreliable

A group variable is a Boolean dial after aliases and complements have been identified. Here $F$ is a list of $m$ **positive not-all-equal triples** on $n$ groups. A row $(u,v,w)$ is satisfied when both values occur. Write $N$ for the explicit input length. Every active group occurs in the input.

For an incidence matrix $B$ over $\mathbb F_3$ and Boolean $x$ the following description is exact.

$$F(x)=1\quad\Longleftrightarrow\quad Bx=\mathbf 1+e,\qquad e\in\{0,1\}^{m}.$$

A valid row has ordinary sum 1 or 2. Rows of sum 0 or 3 vanish modulo three. Note 21 attempted the stricter target $e_j=0$ on selected rows.

- **Which rows were edited?** A question about provenance. The generator can label them after a blind run. A valid edit can leave a particular key unchanged.
- **Which rows will need sum two?** A question about a key. If $x$ works, so does $\mathbf 1-x$, and their exception vectors are complements. No input-only predictor can always label a single row for an unspecified key. With a uniform choice of those two orientations the expected accuracy of any fixed prediction is one half. This ambiguity leaves open the possibility of selecting a convenient orientation or finding *some* admissible vector.
- **Which rows can guide a small local system?** A question about computational usefulness. This is what the new screen addresses. All rows still constrain the returned key.

Monotone linear NAE-3-SAT with exactly four occurrences per variable is NP-complete [1]. Here linear means two different triples share at most one vertex. These local counting restrictions alone give no known general algorithm.

## 2. The screen and the local substitution

### Before elimination

Join two vertices whenever they share a row. Let $\Gamma(u)$ be the open neighborhood of $u$. For $t=\{u,v,w\}$ define

$$s(t)=\sum_{\{i,j\}\subset t,\ i\ne j}
  \mathbf 1\{|\Gamma(i)\cap\Gamma(j)|\ge2\},$$

where the sum runs once over the three unordered pairs. The third member of $t$ already counts as one common neighbor. A pair scores only if there is another. This is related to triangle counts in community detection [2]. Note 21 used a related pair test. The change here is to require **two supported pairs in the same row** before that row can connect a system.

Take components using just rows with $s(t)\ge2$. In one variant, also include deferred rows lying wholly within a single such component. This cannot enlarge a component. The detectors take only the number of variables and triples. For bounded degree the score pass takes linear work with bounded adjacency lists. It is polynomial without the degree bound.

### From field coordinates to independent bits

Within each selected component seek a proper three-coloring. A rainbow triple sums to zero modulo three. The converse fails for a monochromatic triple, so test each proposed coloring explicitly. Eliminate the homogeneous system $B_C y=0$. Adding a constant to every coordinate preserves the equations and the rainbow test. Pin one free coordinate to zero and enumerate $3^{d_C}$ settings, where $d_C$ is the nullity minus one. If there are too many settings or no coloring is found, put all rows of the component back into the remaining problem. Isolated variables start uncommitted.

Pick one color per successful component as flexible. In each rainbow row, require the two other vertices to have opposite Boolean values. This suffices regardless of the third bit. Keep only these pair equations. A parity union-find gives a signed substitution

$$x_v=z_{\rho(v)}\oplus \sigma_v.$$

The two nonflexible classes can consistently receive opposite values. Distinct connected pieces of their pair graph keep separate orientation bits. Each flexible vertex keeps its own bit. **A solution to the substitution is sufficient. Some original keys may have been excluded.**

### How the implementation chooses a color

For each three-component deferred row use its unordered triple of component IDs as a signature. In each component rank a color by the sum, over signatures, of the number of pairs of its occurrences with that signature. Break ties by three-component occurrences, total deferred occurrences and then the smaller color. Try this starting color and two cyclic rotations.

In each start, reduce the number of unprotected deferred rows by changing one component's flexible color at a time. For this score, a row is protected if it has an uncommitted vertex appearing in just one deferred row or contains both nonflexible colors of the same component. Take strict improvements only, in component order, until a pass changes nothing. There are at most $m$ improvements. Because the pair graph can be disconnected, protection is a prediction. Actual parity relations and the final witness are checked separately.

The program tries at most six maps, with and without the within-component additions. It stops generating maps if it obtains zero cover width. It prefers smaller remaining cover, then fewer dense rows, then earlier map. The local enumeration cap is $\min(6,\lfloor\log_3(96m)\rfloor)$. Exceeding it releases rows. Failure of all maps leaves the original problem open.

## 3. Solving the remaining rows

### Exact rules once a substitution is fixed

All subsequent reductions in this section are exact for that particular restriction, up to the explicit resource cap.

1. A row with opposite literals is already true. Three identical literals contradict the restriction. A row with two identical literals $a,a$ and a third $b$ requires $a\ne b$. Contract that parity and repeat. Permutations and simultaneous complementation preserve NAE, so duplicate rows can be discarded.
2. A variable occurring in only one row can be reserved to satisfy it. Remove the row, solve the rest and back-substitute, giving its literal the opposite value to a surviving literal. Two or more reserved variables cause no issue when the removals are undone in reverse order.
3. On what remains, match as many rows to distinct incident variables as possible by augmenting paths. Start at unmatched variables and visit incident rows. From each newly reached row visit its assigned variable. An unmatched row cannot be reached, since that would yield an augmenting path. Each time a row is first reached from variable $u$, assign its matched literal on $v$ the opposite value to the literal on $u$. The order is acyclic, and each matched variable receives one assignment. No unreached row touches a reached variable. Thus every solution on the unreached part extends to the reached rows, even for signed literals. The code stores these instructions in reverse for reconstruction. This uses the forest principle behind the strong Hall condition [3].

### Converting the remaining search to 2-SAT

Split the unreached rows into independent components. In each choose a hitting set of variables containing at least one variable from every triple. The implementation repeatedly takes the most frequent still active variable, breaking ties by ID. Denote the largest such greedy cover by $q$ and the largest local enumeration parameter actually attempted by $d$. Neither need be minimal.

Fix the cover bits. A row already seeing both values disappears. If the fixed literals all have value $b$, a clause of length at most two demands at least one remaining literal have value $1-b$. An empty demand fails. Solve this 2-CNF by strongly connected components in the implication graph [4]. Global complement symmetry within each component allows its first cover bit to be zero. This is a simple instance of assigning a set of variables to reach a tractable class [5].

For one map, the local trials and the cover search are additive up to polynomial factors. Components are solved separately. An uncapped search of each fixed restriction obeys

$$T(N)\le \mathrm{poly}(N)\left(3^d+2^q\right).$$

The cost of trying a constant number of maps can be absorbed if the parameters bound the maps searched. The implementation skips covers above $\lfloor\log_2(96m)\rfloor$. It always checks a returned key on the input. The capped program runs in polynomial time but can answer `OPEN`. To decide arbitrary instances one would have to ensure that some efficiently found restriction retains a key whenever one exists, and handle impossibility correctly.

A set of $p$ disjoint residual rows in **one** component needs at least $p$ cover variables in that component. This gives a checkable lower bound on every cover used to hit those rows, without proving a bound against algorithms that use other reductions.

## 4. Exact screen on the clean family

### The construction, including the two exceptional pairs

Use $h$ rings of eight blocks, with 12 groups per block. Indices within a ring are cyclic modulo eight. There are $96h$ group variables and $128h$ triples. Inside each block begin with the 16 triples

$$ (A_u,B_v,C_{u\oplus v}),\qquad u,v\in\{0,1,2,3\} $$

using bitwise XOR of two-bit indices. Omit the four with $v=M(u)$ where $M=(0,2,3,1)$ in table order. Call the vertices of the omitted triple indexed by $t$ the slot $A^t,B^t,C^t$. These four slots partition each block. Each vertex has three internal occurrences and one remaining occurrence. Use those remaining occurrences as follows.

- Slot 0 uses $(A_i^0,B_{i+1}^0,C_{i+2}^0)$, and slot 1 uses $(B_i^1,A_{i+1}^1,C_{i+2}^1)$.
- Slot 2 uses $(A_{r,i}^2,B_{\pi_i(r),i}^2,C_{r,i}^2)$. For $i=0,1,2,3$ choose arbitrary permutations of the rings. At the other four positions use the identity.
- Slot 3 pairs $i$ with $j=i+1$ for $i=0,2,4,6$. Suppress slot superscripts in the table.

| Starting block | First row | Second row |
|---|---|---|
| 0 or 2 | $A_i,B_j,C_i$ | $A_j,B_i,C_j$ |
| 4 | $A_i,B_j,B_i$ | $A_j,C_i,C_j$ |
| 6 | $B_i,B_j,C_i$ | $A_j,A_i,C_j$ |

These are the two-change block systems from Note 21. Every pair occurs at most once and every vertex has four occurrences.

### Lemma 1. Local discovery

The internal pair graph is complete tripartite minus the pairs in the four omitted triples. Adjacent vertices have at least two common neighbors in the third type. A restored single-block slot-2 row has the same support property. A cross-block pair has only the third vertex of its row as a common neighbor, since each has only one outside occurrence and all its other neighbors are internal. Thus any crossing row has at most one supported pair, and every within-block row has three. The threshold recovers exactly the 12-variable blocks for every permutation, after any shuffle.

Every independent set of the internal graph meeting two types must lie within one omitted triple and has size at most three. A three-coloring must therefore use the three whole types in some order. The internal matrix over $\mathbb F_3$ has rank ten, verified by the small elimination in `old/check.py`. The two-dimensional space of type-constant vectors with sum zero is its kernel. The selected slot-2 rows preserve that space. Pinning one coordinate leaves only three ternary trials to consider, including the constant case.

Every pair of three-block rows on the same three blocks repeats a color in exactly one block, at its two $C$ vertices. This identifies $C$ without names. Choosing $C$ flexible makes every crossing row either contain a private flexible vertex or an opposite $A,B$ pair, including the first row starting at 4. Hence the first map solves the clean family by local coloring and direct extension alone.

## 5. How much freedom can one key have?

### Theorem 1. A sharp proposed bound

A star in a partial key can be assigned independently of every other star. For an NAE row with distinct variables this is possible exactly when the row already has a fixed zero and a fixed one. Such a partial key describes an axis-aligned subcube, or equivalently an implicant [6]. Let $D(F)$ be the largest number of stars with this property, in the **group coordinates**.

$$\boxed{D(F_h)=30h=\frac{5}{16}n.}$$

**Construction.** In each ring independently put $A=0,C=1$ and let all $B$ variables vary. The only two unmet requirements are in slot 3. At the pair starting at 4, at least one of $B_4,B_5$ must be 1. At the pair starting at 6, at least one of $B_6,B_7$ must be 0. Fix one endpoint from each pair accordingly. All other $B$ values, 30 per ring, can vary independently. Complementing the entire ring is also allowed since every external link includes an opposite pair from a single ring.

If the two pair conditions are retained instead of fixing their endpoints, each has three allowed values. Thus the disjoint union over ring orientations has exactly the following number of keys **inside this product**.

$$\left(2\cdot 2^{28}\cdot3^2\right)^h=2^{29h}3^{2h}.$$

Each orientation is visible in the $A,C$ entries. This proves a lower bound on the full key count, which may be larger. One must not add the sizes of overlapping maximum subcubes.

### Proof that 31 stars in a ring are impossible

Drop all four possibly inter-ring rows for each ring. Even this relaxation has at most 30 stars per ring. Two stars cannot share a triple, so by Lemma 1 at most four occur in a block. A ring with 31 or 32 has either four stars in all eight blocks or a single block with three and the rest with four.

**Step 1.** The three-star case also has its stars in a single type. If they occupied a whole omitted triple, each of the other nine vertices would be in two internal triples touching a star, one with each other type. Each such triple requires its two fixed endpoints to be opposite. This forms a 2-regular simple graph on nine vertices, which has an odd cycle, a contradiction.

For three or four stars in one type, the two other types are fixed uniformly and oppositely. Indeed the bipartite graph on them given by internal rows with stars has minimum degree at least two and at least one vertex of degree three on each side. Each of the three or four starred vertices contributes three edges. A disconnected bipartite graph with four vertices on each side and minimum degree two could only split into two copies of $K_{2,2}$. This is excluded by degree three. Connectedness forces the asserted orientation.

**Step 2.** Pretend the possible missing star has been restored. In the two rows of slots 0 and 1 starting at $i$, let $c_i$ indicate that the starred type in block $i$ is $C$. The total number of stars appearing in this pair of rows is

$$2-c_i-c_{i+1}+2c_{i+2}.$$

If the cyclic sequence is mixed, at least two star removals are required. The sum of the positive excesses above two equals

$$\sum_j c_j\big((1-c_{j-1})+(1-c_{j-2})\big)\ge2.$$

Two or more runs of ones contribute at least two starts. A single nonempty proper run contributes a start and at least one transition at distance two. All these rows have disjoint slots. If no block uses $C$ stars, every transition between starred types $A$ and $B$ creates a row with two stars. A nonconstant cyclic sequence has at least two transitions. Only a uniform starred type is possible with a budget of one removal.

**Step 3.** For uniformly starred $B$, the two exceptional pairs already require two distinct star removals. For uniformly starred $A$ or $C$, one row of slot 3 contains two stars and consumes the one available removal. Slots 0 and 1 therefore still have all their intended stars. Their fixed endpoints force the same orientation around the ring. For starred $A$, compare $B_{i+1}$ with $C_{i+2}$. For starred $C$, compare $A_i$ with $B_{i+1}$. With these orientations, starred $A$ also fails the row $(A_4,B_5,B_4)$, and starred $C$ also fails $(B_6,B_7,C_6)$. Both require another removal. This contradiction proves the bound.

### How to discover the maximum subcube

The repeated color in the two three-block rows identifies $C$. Each of those rows must then use one of each remaining type at its other two positions. This is an XOR relation between the two possible type names in adjacent blocks. The relations connect precisely the eight blocks of a ring. Try its two possible namings locally. Keep the naming with exactly two disjoint demands on pairs of flexible vertices and no other unmet internal row. Choosing $B$ succeeds as above. Choosing $A$ leaves at least one demand on a single vertex in the pair starting at 4. Check each cross-ring row for every orientation of the rings it touches. This gives the discovery algorithm in `cube.py`, using the observed triples alone.

The separate finite audit in `upper.py` checked all $3^{12}$ partial assignments of one block. For zero through four stars it found 120, 240, 168, 48 and 6 valid patterns. Extending blocks in order and enforcing completed rows, the loss budget of two leaves exactly eight patterns per relaxed ring with 30 stars and none with more. All eight handle all inter-ring permutations. This finite computation also gives $8^h$ maximum subcubes, with overlaps. The analytic upper bound above does not depend on this computation.

### Back to 248,832 physical dials

The saved Note 21 quotient has 3,072 variables, 4,096 NAE triples and $h=32$. The detector found a template with 2,112 groups fixed and **960 freely adjustable groups**. One subcube has $2^{960}$ keys. The larger checked product has $2^{928}3^{64}\approx 7.79\times 10^{309}$ keys. Note 21's $6^{32}$ was a lower bound for a smaller subset.

`liftcheck.py` regenerates the signed CNF by seed, checks its original hash and uses Note 21's saved signed aliases. Of 6,635,520 clauses, 3,317,760 become tautologies. Every other clause has a literal already fixed true by the template. The projected nontautological clauses are exactly the two complementary clauses for every NAE triple. Each group appears through 81 physical dials. Those aliases must move together with the indicated signs. Arbitrarily changing individual physical dials is outside the certificate.

## 6. What happens after edits?

### Lemma 2. Locality of the first reduction

Suppose $k$ exchanges each swap one incidence in two distinct triples of the clean family. No row is reused. Require the result to retain degree four and pair uniqueness. The original layout is used only for analysis. These are deliberately loose worst-case upper bounds.

Let $U$ consist of all vertices in the $2k$ changed rows. The same vertices occur there before and after switching, and $|U|\le6k$. A vertex outside $U$ has the same neighbors as before. A row disjoint from $U$ keeps its score. Of at most $24k$ incidences on $U$, the changed rows use $6k$. Therefore at most $18k$ unchanged rows can even touch $U$, and at most $20k$ row positions can change their first-pass selection status.

Mark the original blocks touching $U$ and every block touched by an unchanged row whose status changed. The latter rows each contribute at most two additional blocks since they meet $U$. The number of marked blocks is at most

$$6k+2(18k)=42k.$$

An unmarked block retains exactly its original local system and has no selected link to any other block. Every other component lies entirely in the marked blocks. Thus before doing any field elimination,

$$\boxed{\text{largest selected system}\ \le \max(12,504k).}$$

This is a guarantee on the family, even when the algorithm does not know where the edits occurred. The direct bound by $n$ can be much smaller.

### A conditional logarithmic consequence

For the **first, unrotated** choice of flexible class, also mark every original block sharing an outside row with the first marked set. Each block has 12 outside occurrences, so at most $25\cdot42k$ blocks are now marked. Outside this enlarged set the detector sees the same two repeated three-block rows, with unchanged, separate neighbors. It initially chooses $C$ flexible. Every deferred row away from the enlarged set is protected. At most $48\cdot25\cdot42k$ incidences touch the enlarged set, so the score counting unprotected rows is $O(k)$. The refinement can only decrease that score.

On an intact block the pair graph of the two fixed colors is connected, irrespective of which color is flexible. Any optimistic protection from disconnected colors must touch an originally marked block, contributing at most another $48\cdot42k$ rows. An actual private flexible variable stays private among surviving rows until its row is deleted or contracted. All accepted internal rows already contain opposite literals. Thus either the selected restriction conflicts, or after parity contraction and leaf removal at most $52{,}416k$ rows remain. Matching can only reduce this number. The constants are proof bounds, not estimates of practical costs.

Consequently $q=O(k)$ and the local free dimension is $O(1+k)$ for this first map. Without the cover cutoff we can solve **that restriction** in $\mathrm{poly}(N)2^{O(k)}$ time. For $k=O(\log N)$ this is polynomial. The bound gives no assurance that this map preserves a key after an edit. A conflict or empty restricted system cannot establish impossibility of the input. The reported code uses a stricter practical cap and can try five other maps. The locality argument for the first choice does not automatically extend to the rotations.

## 7. Controls and failure certificates

### An explicit infinite family that the screen misses

Take $L\ge17$, use three sets of $L$ vertices, and create the following triples, with indices modulo $L$.

$$ (A_i,B_{i+s},C_{i+2s}),\qquad s\in\{0,1,3,7\}. $$

All groups have four occurrences. Each pair determines at most one triple. Any graph triangle satisfies $s+t=2u$ for three allowed shifts. All integer expressions lie between zero and fourteen, and these four shifts have no nonconstant three-term arithmetic progression. Every triangle is one of the given triples. Therefore all scores vanish. No row is selected, no leaf is available, and a matching assigning each variable to a different row exists using shift zero for the $A$ variables, shift one for $B$ and shift three for $C$. Hence no variable starts an alternating path. Adjacency via shifts zero and one connects the formula. Every cover needs at least $4L/4=L$ variables. Yet setting all $A$ variables to one and the others to zero solves it. The supplied IDs give the greedy cover of size $L$, checked for five values. This disproves a universal logarithmic cover bound for this particular screen.

### Was selecting the right rows important?

The 120 fresh formulas used 768 or 3,072 groups, with ten seeds at each of six edit levels per size. There were 307,200 triples across this panel, of which 5,000 were altered. The first screen deferred 4,925 altered and 65,950 unaltered triples. If read as an edit detector, recall was 98.5% and precision was 6.95%. A more direct structural measurement is that only 86 selected rows crossed original block boundaries. The largest selected system per formula had a median of 12 groups, down from 288 with the old selection. Maximum sizes across the panel were 34 and 2,208.

These changes were tested on the same 120 inputs, keeping the other steps in place. The comparisons are exploratory. Further tuning needs a new panel.

| Selection or change | Checked keys | What changed |
|---|---:|---|
| Scores randomly reassigned to rows | 0 | Same number of first-pass selections per input |
| Prior row selection | 60 | Note 21 mask with the new downstream method |
| Demand all three pairs | 111 | Tighter first threshold |
| Single first pass | 119 | No rotations or within-component retry |
| Static flexible colors | 116 | No coordinate improvement |
| Omit matching | 120 | Cover needed in 24 cases instead of 12 |
| Full Note 22 | 120 | 41 by leaf removal, 67 by matching, 12 with a cover |

The complete Note 21 method found 92, distinct from the hybrid test with 60. No time ranking follows. The 31 unresolved cases from the prior 120 formulas informed development. Twenty-five of those were closed by matching and six by a cover of at most 14 bits. These are retrospective results.

### How much disruption is too much?

Another experiment preserved one known key by swapping only equal-valued occurrences, with 10 seeds each for 768, 3,072 and 6,144 groups at every level. The known assignment was never given to the solver. The fraction counts changed **rows**, two per exchange.

| Fraction | Note 21 | Note 22 | New cover width |
|---|---:|---:|---:|
| 1/32 | 13/30 | 30/30 | 0–9 |
| 1/16 | 5/30 | 30/30 | 0–10 |
| 1/8 | 1/30 | 30/30 | 0–10 |
| 1/4 | 0/30 | 0/30 | 46–454 |

All 30 failures at one quarter exceeded the cover cap. `obstruction.py` retained sets of disjoint triples in single components for all six attempted maps per lock. The following minimum is taken over 60 attempts per size. Even an optimal cover would exceed the cap on all 180 restrictions.

| Groups | Cover cap | Smallest certified lower bound |
|---:|---:|---:|
| 768 | 16 | 32 |
| 3,072 | 18 | 127 |
| 6,144 | 19 | 283 |

These observations establish neither an asymptotic transition at one quarter nor a lower bound on finding one key. The cap is a design choice.

### Fair interpretation

On 144 earlier degree-preserving randomized controls with 24 through 120 groups, Note 22 found 17 keys. It found zero on 30 larger randomized controls at the three sizes above. Note 21 gave zero on both panels. A separately added mixed random walk [7] found a verified key on all 534 inputs across five panels. Each run started once from random bits, chose an unsatisfied row, and used a random flip with probability 0.30 or a minimum-conflict flip within that row otherwise. Its budget was $10n$ moves. It had no generator labels.

The panels contain only satisfiable cases, verified afterward. They are synthetic coverage tests, with no wall-clock comparison and no standardized competition suite. Even though the walk finds individual keys, the 960-free-group certificate and the sharp upper bound require additional reasoning. Two small impossible examples were checked separately by exhaustively enumerating the bits. The specialized solver correctly abstained in both.

## 8. What is still open?

Can one detect when the first restriction excludes the last valid key and revise just the responsible parity choices? A promising test would preserve two or more compatible pair choices near conflict rows and measure how many such choices must be coordinated. For the dense failures, a more economical cover of the *same* residual triples is already ruled out at the stated budgets. A change in representation, a different solver or a larger budget remains possible.

A universal decision result would require a polynomial way to construct a complete reduction or a covering set of restrictions, to prove that at least one preserves a key on every satisfiable input, and to dispose of every unsatisfiable input within the same bound. The results do not settle P versus NP.

## Sources

1. A. Darmann and J. Döcker, [On simplified NP-complete variants of Not-All-Equal 3-Sat and 3-Sat](https://arxiv.org/pdf/1908.04198), Theorem 2. The exact bounded-occurrence starting class.
2. F. Radicchi et al., [Defining and identifying communities in networks](https://arxiv.org/pdf/cond-mat/0309488), 2004. Triangle support for graph edges.
3. A. Frank, T. Király and M. Kriesell, [On decomposing a hypergraph into k connected sub-hypergraphs](https://egres.elte.hu/tr/egres-01-02.pdf), Theorem 2.2, reviewing the forest representation theorem of Lovász.
4. B. Aspvall, M. Plass and R. Tarjan, [A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://doi.org/10.1016/0020-0190(79)90002-4), 1979. The 2-SAT implication graph.
5. J. Dreier, S. Ordyniak and S. Szeider, [SAT backdoors — Depth beats size](https://doi.org/10.1016/j.jcss.2024.103520), 2024. Background on access to tractable classes, including 2-CNF.
6. D. Kane and O. Watanabe, [A short implicant of CNFs with relatively many satisfying assignments](https://eccc.weizmann.ac.il/report/2013/176/), 2013. Terminology for partial assignments. The sharp formula here uses a different, explicit construction.
7. B. Selman, H. Kautz and B. Cohen, [Noise strategies for improving local search](https://cdn.aaai.org/AAAI/1994/AAAI94-051.pdf), 1994. Motivation for the supplementary control.
8. Boolean Lock Lab, Notes 20 and 21. The saved quotient, aliases, prior algorithm, seeds and earlier outcomes needed for comparison are included in the archive. The screened method, special-family proof and new trials are research proposals in this note.

