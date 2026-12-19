# Note 13 · How many choices remain?

[Illustrated paper](../../research-notes/LockLab-Note-13.pdf) · [Unified solver](README.md) · [Experiment](bounds.py) · [Stress results](results/stress.csv) · [Ten-way benchmark](competition/)

## Three different bounds

For the family of $n=5k+1$ dials in [Note 9](../../research-notes/LockLab-Note-09.pdf), $R(n)=2(n-1)/5$ is the exact minimum worst-case number of other dials a conditional flip needs to read on a hypothetical working key. The cost of discovering the rule from the clauses is a separate question.

[Note 12](../../experiments/depth/proofs.md) measures the depth of one safety proof. On a chain of $k$ blocks its best split-and-propagate proof has depth $1+\lceil\log_2 k\rceil$. Across eligible strict 3-SAT locks the worst-case minimum depth in that proof system grows linearly. A separate argument forces exponentially many leaves on some locks. Algebraic shortcuts can escape this restriction.

**Note 13 counts work for a complete decision.** A failed repair check leaves the alternatives open. The solver must find a key or show none exists. Both successful and failed work contribute to the cost.

## The potential breakthrough to test

The 69-dial example has 16 extra groups. A solver can discover that the four dials in a group agree and still branch on which value they take. A stronger use of that same fact is to replace the four dials throughout the formula by one representative. Once every rule mentioning that representative becomes automatically true, neither value can change the answer. We can defer the choice until we need to reconstruct a key.

The question worth pursuing is how many decisions remain **after** the algorithm exploits these relationships. This example removes an exponential number of branches for one policy on a constructed family. The stronger goal is a polynomial bound on the total cost of discovering and deciding all the remaining pieces. The benchmark gives no guarantee of that kind.

**Recommendation** · Use the mathematical work on proof depth in [Note 12](https://github.com/helenristov/pnp-lab/blob/1e05826e8bceb878e2ebc70a4a7bb37e1b08c027/experiments/depth/proofs.md) as the starting point. Use the combined solver to test proposed bounds and find counterexamples. One useful question is whether recognizing hidden equalities, then simplifying the actual clauses, can reveal smaller independent problems.

This check uses the same solver as the timed benchmark. The additional substitution pass runs separately. We exclude its results from the timed comparisons.

## A contradiction that gets buried in easy choices

Take five Boolean dials. Require every triple of them to include a zero and a one. For each triple $a,b,c$ add both clauses
$(a\lor b\lor c)$ and $(\neg a\lor\neg b\lor\neg c)$.
There are 20 clauses. Among five bits at least three are identical, so this lock is impossible.

Add $k$ four-dial groups. Each group has a center $a$ and three other dials $b,c,d$. Require $a=b=c=d$. Each group has two keys, 0000 and 1111. The core remains impossible at every group setting.

To express $x=y$ in strict 3-CNF, take the binary clauses $x\lor\neg y$ and $\neg x\lor y$. Replace each binary clause $B$ by $(B\lor p)\land(B\lor\neg p)$. In each group use $(x,y,p)=(a,b,c),(a,c,d),(a,d,b)$. This uses 12 clauses per group with no extra dials. In a second version, add $b_j\lor\neg c_j\lor z_j$ to each group, where $z_1=x_1$ and $z_j=b_{j-1}$ thereafter. The added clauses connect the input graph. They are redundant because each $b_j=c_j$. These clauses disguise the independence of the groups.

### Measured work

The same main split counts occurred in both versions. A main split commits to exploring two remaining alternatives if necessary. Trial settings and repair checks are counted separately.

| Groups | Dials | Original main splits | After substitution |
| ---: | ---: | ---: | ---: |
| 0 | 5 | 0 | 0 |
| 3 | 17 | 7 | 0 |
| 4 | 21 | 15 | 0 |
| 8 | 37 | 255 | 0 |
| 12 | 53 | 4,095 | 0 |
| 16 | 69 | 65,535 | 0 |

At 69 dials, the original solver visited 131,071 main search nodes and made 786,456 individual trial calls, plus six repair checks. After substitution there was one main node, 14 trial calls and six repair checks, plus the work of preprocessing. This experiment counts operations. These numbers are not elapsed-time ratios.

### Why the count doubles

This argument applies to the exact scoring, propagation, repair and probing policies in the included code for these encodings. The measured range is $0\le k\le16$. The implementation supports at most 128 dials. Extending the same mathematical policy to unbounded size, with adequate storage and exact arithmetic, makes the growth statement asymptotic.

1. Each group yields six binary clauses on the three center-to-leaf links. The solver recognizes the equalities. It keeps the original triples and the derived binaries in its scoring. A sign of the center gets weight $6+3\cdot4=18$ and each sign of any other group dial gets $4+4=8$. The corresponding scores are $19^2=361$ and $9^2=81$. Redundant connecting clauses can only increase the scores of the still-unset group dials. Each complete group already has 18 unresolved clauses on four dials, so the sparse-graph separator rule stays off.
2. Before the first repair each core dial scores $7^2=49$, except that the optional first connector raises dial 1 to $8\cdot7=56$. For $k\ge3$ the ten root probes see only group dials. Both settings survive, each implying the same setting for its whole group. Any extra links learned stay inside that group. No key can be accepted.
3. The repair routine minimizes the smaller sign weight. It chooses core dial 1 and sets it to one. To see why this succeeds, each of six threatened negative clauses tests two other core dials at one while dial 1 is zero. The other two core dials must then both be zero, giving three zeros. Six propagation conflicts certify the move vacuously on this impossible input. The optional first connector is now satisfied.
4. After that commitment each remaining core dial has three positive and three negative unshortened triples, plus three negative binary clauses. Its score is $(1+3)(1+3+12)=64$. A second proposed root repair prefers a core dial at zero. Its opposite, one, immediately conflicts because the other three must be zero. The current repair routine returns control to ordinary search in that case. It does not commit another repair.
5. At least four group dials remain until the last group has been assigned. All score above 64. Both trials on any group dial set all four consistently. In the connected version, a connector is either already true, still open or reduces to a consequence of the next equality. It never forces a different group's choice. Internal nodes probe only the highest four dials and run no repairs. Consequently every main split consumes exactly one group, both children remain impossible, and neither child escapes the remaining groups. With none left, the core closes by probing. A second one is impossible, and after a one and a zero either setting of the next dial leads to three alike by propagation.

For a subtree with $j$ groups left, the remaining split count therefore satisfies

$$
S(0)=0,\qquad S(j)=1+2S(j-1).
$$

The full run for $k\ge3$ has $S(k)=2^k-1=2^{(n-5)/4}-1$ main splits. At $k=1,2$ the root can already probe the core, so the full-run formula has those exceptions. This is a limitation of a particular policy. The family itself is easy.

## A polynomial-time change that removes the example

Resolve the opposite padding literals to recover binary clauses. If both $(u\lor v)$ and $(\neg u\lor\neg v)$ hold, the signed literals have opposite truth values. Traverse the resulting graph, tracking which dials equal a representative and which are its complement. Contradictory labels prove impossibility. Substitute those representatives throughout the clauses, remove repeated literals and drop clauses containing opposite literals. A solution expands by reversing the substitutions, and every original solution respects them.

For these locks, substitution removes every added clause, including the connectors. Only the five-dial core remains. The test applies a generic syntactic rule without knowing the group boundaries. The change is deliberately separate from the original engine.

**Control** · The rule changed none of the published 2,160 formulas and both versions made 10,137 main splits there. A solver can still discover links during search. The preprocessor only detects links exposed by this particular initial resolution step. It also requires processing time. Its benefit on the constructed family gives no reason to expect a general runtime gain.

## The bound worth extending

[Note 9](https://github.com/helenristov/pnp-lab/blob/1e05826e8bceb878e2ebc70a4a7bb37e1b08c027/papers/Safe-Turn-Bounds.pdf) counts the readings used by a conditional flip on a particular family. [Note 12](https://github.com/helenristov/pnp-lab/blob/1e05826e8bceb878e2ebc70a4a7bb37e1b08c027/experiments/depth/proofs.md) bounds proof depth under specified rules and gives a constructive separator argument. Here is a sufficient condition for combining those ideas with algebra. This is a proposed analysis, separate from the measured code.

**A simple sufficient bound.** Write $N$ for the encoded input length. Suppose a deterministic polynomial-time reduction leaves $r$ free bits, and each bit string can be checked and, when valid, expanded into a key in polynomial time. At least one string must succeed on each solvable input, and none may succeed on an impossible one. The decision cost satisfies

$$
T(N)\le p(N)+2^r q(N)
$$

for polynomials $p$ and $q$. If $r\le c\log_2 N$ for a fixed constant $c$, then $2^r\le N^c$. This would give a polynomial algorithm. For $N=1{,}024$ and $c=2$, at most 20 bits would remain, permitting at most 1,048,576 candidates. No such uniform bound has been shown.

**Why independent pieces matter.** Suppose the remaining clauses separate into components sharing no dials. If component $i$ has $v_i$ active dials and consistent necessary linear equations with matrix $A_i$ over the binary field, Gaussian elimination leaves

$$
r_i=v_i-\mathrm{rank}(A_i)
$$

free bits. Check all other clauses in that component on each candidate until one works or all fail. A failed component proves impossibility. Otherwise the local keys concatenate. The worst-case number of candidate checks is bounded by $\sum_i 2^{r_i}$. This avoids enumerating the Cartesian product of component choices. For example, ten independent components with ten free bits each require at most $10\cdot 2^{10}=10{,}240$ local checks. Joint enumeration would allow $2^{100}$ settings.

A large $r_i$ alone does not imply hardness. In the 69-dial example, the equalities leave the 16 representatives free. Rewriting proves that all 16 can be dropped because no unresolved clause needs them. This is why we count only active dials after sound simplification.

**A more general conditional claim.** Fix constants $a,b$. At each stage apply sound, polynomial-time reductions that preserve satisfiability and allow keys to be reconstructed. Separate components that share no variables. For each connected remainder on $v$ dials, use either of the following tests.

- If polynomially extracted necessary linear equations are inconsistent, close the component. Otherwise let their rank over the binary field be $q$. If $v-q\le a\log_2 N$, enumerate their at most $2^{v-q}\le N^a$ completions and check all remaining clauses. This decides the component even when it contains ordinary clauses.
- Otherwise look for at most $b$ dials whose removal breaks the graph of co-occurring variables into pieces of at most $v/2$ dials. Take the first such set in a fixed order. Try its at most $2^b$ assignments. For each assignment check for immediate contradictions and solve the independent pieces separately. One failing component rejects that assignment. Compatible keys on disjoint pieces combine directly.

Assume reductions introduce no fresh dials, component data stay polynomial in $N$, and one of the tests always succeeds on every component reached by this fixed procedure. Trying all separator candidates costs at most $O(v^b)$ graph tests per visit. There are at most $\lceil\log_2 n\rceil+1$ levels of halving, with at most a factor $2^b$ growth per level in the sum of variable counts, since pieces for a fixed assignment are disjoint. Consequently the total number of component visits and the cost of each are polynomial in $N$. This argument includes discovery costs under the stated assumptions. It handles both solvable and impossible inputs.

**Open issue.** A proof for general 3-SAT would need a procedure with a guarantee covering every input, including every residual problem, or a different universal argument. A bounded number of trial calls, a short repair description, or a fast route through selected locks does not supply that guarantee. A counterexample to a particular strategy cannot prove P differs from NP.

### What to investigate next

1. Extend the polynomial-time detectors for hidden equalities and parity relationships. Measure which choices they actually remove.
2. Identify independent pieces after substitution. When separation requires some shared dials, count the work of finding and assigning them.
3. Measure each $r_i$ and look for families that defeat both a logarithmic bound and efficient decomposition. Include impossible instances and failed discovery attempts.

## Reproduce the check

Run from the repository root. The [Python experiment](bounds.py) contains the generator, preprocessing, model reconstruction and checks. Use Python 3.12 and a C++17 compiler with 128-bit integer support on Linux or WSL. No third-party Python packages or SAT solvers are required.

```sh
python3 -B -S benchmarks/unified/bounds.py --repo . --out benchmarks/unified/rerun.csv
cmp benchmarks/unified/results/stress.csv benchmarks/unified/rerun.csv
```

The experiment runs 34 constructed cases, including the base case in both layouts, and 600 seeded small tests. For each small test it checks all assignments, verifies projection and expansion and compares solver decisions. The command above also checks the 2,160 benchmark cases using the archived inputs in this repository.

The checker verifies formula hashes against the repository manifest, compares decisions with the recorded labels and rechecks all returned keys. See [stress.csv](results/stress.csv) for work counts and [bound-checks.txt](results/bound-checks.txt) for recorded control results.
