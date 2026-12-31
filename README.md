<a name="top"></a>

# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

## From a Simple Lock to Mathematical Proof

LockLab began with a deceptively simple question.

**If checking a combination is easy, why can finding one be so difficult?**

What started as an interactive experiment with Boolean locks grew into a research project spanning mathematical proofs, algorithm design, computational complexity and software verification.

| [Benchmark coverage](#benchmark-results) | [Verified flagship answers](#flagship-answers) | [Direct certification](#solver-guide) |
|:---:|:---:|:---:|
| **100%** | **5,403** | **44.6×** |
| Adaptive Frontier certified all 2,855 records across 23 families, including retries | Every answer returned by the two flagships checked out | 625 direct certifications, up from 14 |

> **[Mixed study · 220/220 formulas certified](#flagship-guarantees)** with 114 verified SAT assignments and 106 verified UNSAT refutations. Frontier’s released backdoor covered 200 inputs. An experimental budget covered the final 20 at 144 variables.

> **[Paper 15 · An exponential lower bound for unrestricted PR⁻](research-papers/15/)**<br>
> *Working paper pending independent review*
>
> Gaussian elimination solves 3-XOR systems in polynomial time. Paper 15 proposes that on random 4-regular 3-XOR systems, **every PR⁻ refutation requires exponentially many clause additions** with high probability, even when clauses can be arbitrarily wide and any number of wide steps is allowed.
>
> The bound also covers deletion of learned clauses. Proofs must keep every input clause and use only the original variables.
>
> [Read the paper](research-papers/15/LockLab-15.pdf) · [Adversarial audit](research-papers/15/LockLab-15-Audit.pdf) · [Full verification package](research-papers/15/LockLab-15-Source-and-Checks.zip) · [Scope and examples](#unrestricted-pr)

> ### ▶ [Open the interactive guide to the solvers](https://helenristov.github.io/pnp-lab/solver-guide.html)
> Step through how Unified-SCC, Native-SCC and Frontier solve real formulas: hidden 2-SAT, hidden parity, Horn chaining, model repair, and a 22-variable formula where Frontier says UNKNOWN and both general solvers search. Every solver result is a recorded run, and solution counts are recomputed in your browser.

[Interactive guide](https://helenristov.github.io/pnp-lab/solver-guide.html) · [Try the lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Compare solvers](#solver-guide) · [Polynomial-time guarantees](#three-sat-families) · [Reproduce the results](#run) · [Research status](#research-achievements)

---

## <img src="docs/section.svg" width="5" height="21" alt=""> 1. The beginning — Understanding the problem

Imagine a lock with 100 switches. Each switch can be on or off. The lock opens only when every rule is satisfied.

Checking a proposed combination is straightforward. Finding a working combination could involve examining an enormous number of possibilities. With 100 switches, there are

$$
2^{100} \approx 1.27 \times 10^{30}
$$

possible combinations.

In **Boolean satisfiability (SAT)**, the switches are variables, the rules are clauses and a working combination is a satisfying assignment. In 3-SAT, each clause contains at most three literals, such as “switch A is on, switch B is off, or switch C is on.”

The difference between checking a solution and finding one motivates one of computer science’s most famous open questions, **P versus NP**.

[Explore the original interactive lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · **[Then see how the solvers open it, step by step](https://helenristov.github.io/pnp-lab/solver-guide.html)**

---

<a name="research"></a>
<a name="research-notes"></a>
<a name="research-papers"></a>
<a name="key-findings"></a>
<a name="3-breakthroughs-and-key-insights"></a>
<a name="mathematical-results"></a>
<a name="4-research-papers-by-focus-area"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 2. Discovering mathematical structure

The early research asked why some seemingly difficult problems are easy to solve. It investigated hidden relationships between variables, forced assignments, independent groups of constraints and algebraic representations of Boolean formulas. Later studies examined the cost of discovering those relationships and proving that they hold.

One central finding was that the requirements placed on a representation can change how much information it must retain.

| What must a smaller representation preserve? | What must still be recoverable? |
|---|---|
| Number of solutions | The exact count of working combinations |
| Complete solution set | Exactly which combinations work |
| Satisfiability | Whether at least one combination works |

A limit on compression under one requirement does not automatically carry over to another. This distinction runs through LockLab’s **44 research notes and 15 working papers**.

[Research notes](research-notes/) · [Working papers](research-papers/) · [Evidence and open claims](research-notes/REVIEW.md)

---

<a name="solver-guide"></a>
<a name="flagship-solvers"></a>
<a name="earlier-solvers--research-and-development-history"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 3. Developing the solvers

Experiments with individual mathematical techniques led to three principal research engines.

| Solver | Purpose | Primary strength |
|---|---|---|
| **[Unified-SCC](solvers/scc/unified_scc.py)** | Study how deductions affect search | Algebraic reasoning and model repair |
| **[Native-SCC](solvers/scc/native_scc.py)** | Solve a broad range of benchmark inputs | Optimized C++ execution and variable selection |
| **[Frontier](solvers/frontier/)** | Recognize structure in polynomial time | Direct certificates and optional [adaptive search](solvers/frontier/BACKDOORS.md) |

**Unified-SCC** combines mathematical inference, structural recognition and model repair. It provides a way to study how individual deductions affect the search tree.

**Native-SCC** answered 2,842 benchmark records in the original flagship comparison. Its fallback engine supports up to 256 variables, compared with 128 for Unified-SCC.

**Frontier** combines [ten polynomial-time recognition methods](solvers/frontier/#the-frontier-pipeline). They include [majority voting and spectral refutation](solvers/frontier/NINE-METHODS.md) and [parity plus multiple clauses](solvers/frontier/PARITY-PLUS.md). Direct Frontier returns a checkable assignment, a refutation or `UNKNOWN`.

**[Adaptive Frontier](solvers/frontier/BACKDOORS.md)** is its optional search mode. When a formula resists direct recognition, the tree branches on a variable and applies Frontier again. Different branches can use different variables.

> **44.6× as many direct certifications.** On the same 2,855 benchmark records, Frontier certified 625, including all 14 recognized by [Paper 06’s binary certification stage](research-papers/06/) and 611 additional cases. This comparison measures coverage. The flagship totals in Section 7 also include general search.

[Solver guide](solvers/scc/) · [Frontier research](solvers/frontier/) · [Direct Frontier results](solvers/frontier/multi-clause/LockLab-Frontier-Multi-Benchmark.csv) · [Adaptive results](#adaptive-results) · [Earlier engines](solvers/)

---

<a name="three-sat-families"></a>
<a name="mathematical-procedures"></a>
<a name="flagship-guarantees"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 4. Establishing polynomial-time guarantees

> **[Mixed study · 220/220 certified](#parity-plus-clauses)** · **114 SAT** and **106 UNSAT**<br>
> The released bounded backdoor certified 200 formulas through 132 variables. At 144 variables, a separate trial doubled the leaf budget and certified the remaining 20, adding **9 SAT** and **11 UNSAT**.
>
> **[Why the guarantee is limited](#mixed-scope)** · The extra clauses can express arbitrary 3-SAT constraints on independent graph variables. A deterministic polynomial-time solver for **every permitted Mixed formula** at unbounded sizes would therefore imply **P = NP**. The 220 results establish coverage of this sample.
>
> [144-variable report (PDF)](solvers/frontier/mixed-144/LockLab-Mixed-144.pdf) · [All 220 results](solvers/frontier/mixed-144/combined-220.csv) · [Verification package (ZIP)](solvers/frontier/mixed-144/LockLab-Mixed-144-Checks.zip) · [Reproduce both studies](solvers/frontier/mixed-144/#reproduce-the-checks)

**Direct Frontier certified 625 of 2,855 records (21.89%).** All 545 earlier decisions were preserved. The [archived adaptive certificates](#adaptive-results) cover the other 2,230 records, bringing verified coverage to **100% across 23 families**.

[Compare the families](solvers/frontier/results/multi-families.csv) · [Inspect each benchmark result](solvers/frontier/multi-clause/LockLab-Frontier-Multi-Benchmark.csv) · [Full verification package (ZIP)](solvers/frontier/multi-clause/LockLab-Frontier-Multi.zip)

**Which families have polynomial-time guarantees?** The SAT and UNSAT columns describe what each procedure can certify as the formulas grow. A one-sided test can certify only one verdict. If the test fails, it leaves the formula undecided.

| Formula family | LockLab procedure | SAT | UNSAT | Scope |
|---|---|:---:|:---:|---|
| 2-SAT | Strongly connected components | ✅ | ✅ | All 2-CNF formulas |
| Horn / dual Horn | Unit propagation | ✅ | ✅ | Both classes |
| Renamable Horn | Find a renaming, then propagate | ✅ | ✅ | Horn after renaming |
| Certified binary-equivalent 3-SAT | Reduce to 2-SAT | ✅ | ✅ | Verified reduction |
| Affine / XOR systems | Gaussian elimination | ✅ | ✅ | Recognized parity systems |
| **[Graph parity plus one clause](#parity-plus-one)** | Charge sum and spanning tree | ✅ | ✅ | Connected, simple, bridgeless cubic graph and one extra triple on distinct edges |
| **[Parity plus multiple clauses](#parity-plus-clauses)** | Check projected parity patterns | ✅ | ✅ | Recognized blocks with rank $r \leq \lfloor 2\log_2 N\rfloor$ |
| **[Graph parity with bounded dimension](solvers/frontier/mixed-144/#polynomial-guarantee)** | Fixed backdoor and unit propagation | ✅ | ✅ | Recognized cubic graphs with $2^d \leq N^3$ in the release or $2^d \leq 2N^3$ in the trial |
| Formulas with a covering clause–variable matching | Bipartite matching | ✅ | — | Every clause matched |
| Formulas admitting bounded elimination | Davis–Putnam elimination | ✅ | ✅ | Within the stated limits |
| **[3-SAT with logarithmic deletion backdoors](solvers/frontier/BACKDOORS.md#exact-minimum-backdoors)** | Find the set and try its assignments | ✅ | ✅ | **2-CNF, Horn or dual Horn** |
| [Dense planted or SAT-conditioned random 3-SAT](solvers/frontier/nine-methods/SAT-guarantee.md) | Majority vote and check | High probability | — | $m \geq \lceil c n^{3/2}\rceil$, fixed $c>0$ |
| [3-SAT passing the spectral test](solvers/frontier/NINE-METHODS.md#method-9--spectral-refutation) | Exact spectral bounds | — | ✅ | Strict certificate inequality |
| Sparse random 3-SAT | Structural recognition | ◐ | ◐ | Recognized cases |
| Hidden algebraic structure | Algebraic recognition | ◐ | ◐ | Recognized cases |
| [Unrestricted Mixed family](#mixed-scope) | Projection or bounded backdoors | ◐ | ◐ | Only recognized cases. A polynomial guarantee for all inputs would imply **P = NP** |
| [Random 3-SAT near ratio 4.26](solvers/frontier/ratio-4.26/) | Fixed deletion sets | ❓ | ❓ | Typically over $n/12$ deletions |
| [Signed projective triples](solvers/frontier/backdoor-growth/#projective-triples) | Deletion to 2-CNF | ❓ | ❓ | Exactly $(n-1)/2$ deletions |
| Pigeonhole formulas with too many pigeons | Branching and refutation | — | ❓ | No polynomial bound shown |
| **Arbitrary unrestricted 3-SAT** | All current procedures | ❓ | ❓ | **Open.** The [bounded tree](solvers/frontier/BACKDOORS.md#a-worst-case-bound-for-every-input) decides every input with a checked certificate in O(1.8393ⁿ · poly(N)) time. |

**Key**　✅ Established within scope　·　◐ Restricted cases　·　❓ Unestablished　·　— Unsupported or inapplicable

<a name="parity-plus-clauses"></a>

<details>
<summary><strong>Mixed · How Frontier certified 220/220 formulas and where the guarantee ends</strong></summary>

A Mixed formula combines graph parity equations with extra three-literal clauses. The [144-variable trial](solvers/frontier/mixed-144/) revisited the 20 inputs that the [published depth study](solvers/frontier/mixed-depth/) left undecided. Of the 220 study inputs, only the 80 at 24–60 variables overlap the 2,855-record benchmark.

| Variables | Procedure | SAT | UNSAT | Maximum depth |
|---|---|---:|---:|---:|
| 24–60 | Released backdoor | 55 | 25 | 15 |
| 72–84 | Released backdoor | 24 | 16 | 19 |
| 96–120 | Released backdoor | 19 | 41 | 26 |
| 132 | Released backdoor | 7 | 13 | 28 |
| 144 | Experimental budget | 9 | 11 | 30 |
| **All 220 inputs** | **Combined** | **114** | **106** | **30** |

**What changed at 144 variables?** The graph had 49 independent edge variables. Direct method 10 saw projected rank 49 against a limit of 32. The released backdoor allowed 48 independent edges and returned `UNKNOWN` before branching. After inspecting the input sizes, we doubled the budget in a separate copy, raising the limit to 49. The trial kept the same variable order and unit propagation. The released solver is unchanged.

**What stays polynomial?** Let $N$ be the canonical DIMACS length in bits and $d$ the number of edges outside a spanning tree. Fixing those edges leaves a tree that unit propagation resolves. The search visits at most $2^d$ leaves. The release requires $2^d \leq N^3$ and the trial requires $2^d \leq 2N^3$. Both bound the leaf count by a polynomial, with polynomial work per node.

**What did the trial measure?** The deepest visited path per input ranged from 20 to 30 decisions, with a median of 27. Median leaves rose from 22,823.5 at 132 variables to 42,113 at 144. Across all 220 runs the measured depth stayed below $\lfloor 2\log_2 N\rfloor$. This observation does not establish a bound for larger inputs.

**How were the answers checked?** All nine assignments satisfied every original clause. An independent tree checker and DRAT-trim accepted all eleven refutations. The tree checker processed 1,313,979 proof lines. The evidence checker rejected all 20 deliberately damaged copies.

**Where does the cutoff stop working?** For this generator, $d=n/3+1$ grows linearly with the number of edge variables. The [size bound in the report](solvers/frontier/mixed-144/LockLab-Mixed-144.pdf#page=3) shows that even the doubled graph budget excludes every permitted draw from 156 variables onward in the 12-variable sequence. This limits the admission rule. It gives no lower bound on actual search time.

[Per-input results](solvers/frontier/mixed-144/LockLab-Mixed-144.csv) · [Earlier 200 certificates](solvers/frontier/mixed-depth/LockLab-Mixed-Depth-Checks.zip) · [New 20 certificates](solvers/frontier/mixed-144/LockLab-Mixed-144-Checks.zip)

</details>

<a name="mixed-scope"></a>

<details>
<summary><strong>Why a polynomial-time guarantee for unrestricted Mixed would imply P = NP</strong></summary>

**The distinction is between a fixed sample and every possible draw.** The [generator](benchmarks/cases.py#L50-L90) requires three distinct variables within each extra clause. It permits repeated clauses across draws. The unrestricted mathematical family allows all choices satisfying these rules at arbitrarily large sizes.

1. **The parity equations leave free choices.** Pick a spanning tree. Any assignment to the edges outside it extends uniquely to the tree edges. Each leaf equation fixes one edge. Even total charge makes the final equation consistent.
2. **The extra clauses can constrain those choices directly.** As the graph grows, there are enough independent edges and enough extra clauses to represent any 3-SAT instance with three distinct variables per clause. Repeated clauses can fill unused slots without changing satisfiability.
3. **Satisfiability is preserved in both directions.** A satisfying assignment extends through the tree. Any satisfying Mixed assignment restricts to a solution of the original clauses. The construction has polynomial size.

[Three-distinct-variable 3-SAT is NP-complete](https://arxiv.org/abs/1912.08032). A deterministic solver that always decides every permitted Mixed input in polynomial time would therefore imply **P = NP**. A procedure that can return `UNKNOWN` on such inputs falls short of that guarantee. The argument gives no hardness claim for typical random draws.

[Full argument, page 2](solvers/frontier/mixed-144/LockLab-Mixed-144.pdf#page=2) · [What the 20 samples actually contain](solvers/frontier/mixed-144/support-144.csv)

</details>

<a name="parity-plus-one"></a>

<details>
<summary><strong>Method 10 · Why can Frontier decide graph parity plus one clause?</strong> · 160/160 controls verified</summary>

Each variable labels an edge. At every vertex, the three incident bits must XOR to a prescribed bit called the **charge**. Four clauses encode each vertex equation. Frontier reconstructs the graph from those clauses and identifies one additional clause on three distinct edge variables.

- **Odd total charge gives UNSAT.** Adding the vertex equations modulo two cancels each edge variable because it appears twice, leaving $0=1$. The equations and their source clauses certify the contradiction.
- **Even total charge gives SAT.** Set one edge to satisfy a literal of the extra clause. Removing that edge leaves the graph connected. Frontier builds a spanning tree, sets the other non-tree edges to zero and solves from the leaves to the root. Even total charge ensures the root equation holds.

This polynomial-time guarantee applies at every size under the graph conditions in the table. For each of 80 graphs we tested one even and one odd charge pattern. Independent checks confirmed **80 SAT assignments and 80 UNSAT refutations**. At 60 variables, coverage rose from **2/40 to 40/40**.

The original benchmark contains no one-clause instance. Its 80 pure parity inputs have no extra clauses, and its 80 Mixed inputs have 42–105. The extended method retained all 160 one-clause control results.

[Method and proof](solvers/frontier/PARITY-ONE.md) · [Control results](solvers/frontier/ten-methods/LockLab-Frontier-10-Controls.csv) · [Independent checks](solvers/frontier/ten-methods/)

</details>

<details>
<summary><strong>What do methods 8 and 9 guarantee?</strong> · Dense 3-SAT results and limits</summary>

**8 · Majority voting finds SAT assignments.** Set each variable to its more frequent sign, break ties toward false and check every clause. The standalone vote and check take $O(n+m)$ word operations for $n$ variables and $m$ triples. Under the stated density condition, the probability of finding a satisfying assignment tends to one as $n$ grows in either of two models.

- **Planted** draws a uniform assignment and samples independent clauses uniformly from those it satisfies.
- **SAT-conditioned** samples uniform random clauses and conditions the entire formula on satisfiability.

Each clause uses three distinct variables. Clauses may repeat. The same high-probability guarantee already holds for $m \geq 33n\ln n$ as $n$ grows. This is a sufficient condition. A failed vote leaves the formula undecided. [Sampling assumptions and proof](solvers/frontier/nine-methods/SAT-guarantee.md)

**9 · Spectral refutation certifies UNSAT.** Pair original triples sharing exactly two variables and check a strict inequality using exact integer bounds on two matrices. Passing the test gives a polynomial-time, checkable refutation. Density alone does not ensure that this implementation passes. Feige and Ofek proved high-probability success for a specific refuter. Establishing that success rate for Frontier’s choice of pairs and bounds remains open. [Criterion and proof](solvers/frontier/NINE-METHODS.md#method-9--spectral-refutation)

| Comparison | Seven methods | Nine methods | Added |
|---|---:|---:|---:|
| [Main benchmark](solvers/frontier/nine-methods/LockLab-Frontier-9-Audit.csv) | 543 / 2,855 | **545 / 2,855** | 2 SAT |
| [Satisfiable pilot](solvers/frontier/nine-methods/pilot_sat.csv) | 87 / 140 | **105 / 140** | 18 SAT |
| [Uniform random pilot](solvers/frontier/nine-methods/pilot_spectral.csv) | 26 / 90 | **30 / 90** | 4 UNSAT |

The two new benchmark assignments came from majority voting. Spectral refutation added no main benchmark decisions. All four new pilot refutations occurred at $m=10n^{3/2}$. Ten controls overlap the main benchmark, so the pilot totals are reported separately. Neither density result settles fixed-ratio 4.26 or unrestricted 3-SAT.

[Replay instructions and independent checks](solvers/frontier/nine-methods/)

</details>

**When do backdoors guarantee polynomial time?** The fixed procedure works in polynomial time when deleting $O(\log N)$ variables always suffices to reach 2-CNF, Horn or dual Horn. Here $N$ is the input length in bits.

The original study found **2,091** qualifying records among 2,312 direct declines at the cutoff of $\lfloor 2\log_2 N\rfloor$ deletions. The two majority-vote additions exceeded that cutoff. All 80 Mixed records now decided directly met it. That leaves **2,011 of the current 2,230 direct declines** with qualifying deletion sets. Of those, **2,000** came from SATLIB at just 50 variables. **None of 3,399 larger SATLIB formulas** met the same cutoff.

[Growth report (PDF)](solvers/frontier/backdoor-growth/LockLab-Backdoor-Growth.pdf) · [Results (CSV)](solvers/frontier/backdoor-growth/LockLab-Backdoor-Growth.csv) · [Full verification package](solvers/frontier/backdoor-growth/#reproduce-the-study)

<details>
<summary><strong>Which records qualified, and what can we prove?</strong></summary>

All 2,091 originally qualifying records have a checked deletion set that leaves 2-CNF. They include 1,061 SAT and 1,030 UNSAT answers, representing **2,083 distinct ordered inputs**.

- **SATLIB** supplied 1,000 UF50 and 1,000 UUF50 records. The allowance rises from 28 deletions at 50 variables to just 29 at 75. For uniform random triples at fixed clause density of at least four, the minimum across the three targets exceeds $n/12$ with high probability as the variable count $n$ grows.
- **Mixed parity and random triples** supplied 80 benchmark records at 24–60 variables. None of the 100 larger inputs in the original deletion study met its cutoff. Projection covered 40 of those 100 and the [bounded graph backdoor](solvers/frontier/bounded-mixed/) covered the other 60. The parity blocks alone require at least $n/3$ deletions, enough to rule out that deletion cutoff from 96 variables onward.
- **Repository examples** supplied 11 records. Eight are copies of the projective pair S and U, two duplicate SATLIB inputs and one comes from branch repair. For projective triples, the exact deletion count above applies to 2-CNF. The Horn targets depend on the signs.

Only **four of 3,510 comparison cases** qualified. These results limit what the fixed deletion method can guarantee. They leave the adaptive tree’s running time open and preserve all 2,855 verified benchmark answers.

[Proofs and assumptions](solvers/frontier/backdoor-growth/structural-proofs.md) · [Counts by size](solvers/frontier/backdoor-growth/summary.csv)

</details>

<details>
<summary><strong>Why the two backdoor results differ</strong></summary>

A **deletion backdoor** is a fixed set of variables whose removal from every clause puts the formula in a target class. For 2-CNF, Horn and dual Horn, every assignment to those variables also leaves a formula in that class.

For 3-SAT with minimum deletion size $k$ and input length $N$, finding a set and trying its assignments takes $2^{O(k)}\,\mathrm{poly}(N)$ time. This is polynomial when $k \le c \log_2 N$ for one fixed constant $c$ across the family. The implementation needs sufficient search and leaf budgets to finish.

The **adaptive tree** can use a different set of variables on each path. A single satisfying path suffices for SAT. An UNSAT refutation must close every branch. A small observed tree does not tell us the minimum size of a fixed deletion set or bound the number of nodes on larger inputs.

</details>

<details>
<summary><strong>Why test random 3-SAT at 4.26?</strong> · Search growth and checked answers</summary>

Clause density is the number of clauses divided by the number of variables. For example, **426 clauses ÷ 100 variables = 4.26**. Near this density, the random sample contains both satisfiable and unsatisfiable formulas. At 250 variables, 11 of 20 were SAT and nine were UNSAT.

- **Where the time went.** From 150 to 250 variables, Native-SCC visited 35.2× as many nodes across 20 formulas per size. Time per node stayed near 30 microseconds. On UNSAT inputs, the share of possible nodes reached at depth eight rose from 44.6% to 98.5%.
- **What branching added.** In the earlier 725-record benchmark subset, the tree increased coverage from 433 to 723 decisions. Direct Frontier also returned UNKNOWN on 40 fresh formulas across five densities. The tree supplied 25 assignments and 15 refutations. A separate checker accepted all 40.
- **Where the limits mattered.** At 175 variables, the archived tree run completed nine of ten SAT cases and none of ten UNSAT cases. Native-SCC and Z3 agreed on all 20 outcomes.

These measurements do not establish that exponential time is necessary.

[Illustrated investigation (PDF)](solvers/frontier/ratio-4.26/LockLab-426-Diagnostic.pdf) · [Verification package (ZIP)](solvers/frontier/ratio-4.26/LockLab-426-Checks.zip) · [Corrected backdoor note](solvers/frontier/BACKDOORS.md)

</details>

[Step-by-step walkthroughs](https://helenristov.github.io/pnp-lab/solver-guide.html#examples) · [Runnable examples](solvers/frontier/worked-examples/) · [Recognition methods and limits](solvers/frontier/#the-frontier-pipeline)

---

<a name="how-unified-works"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 5. Investigating model repair

Imagine discovering that every working combination with a particular switch off can be transformed into a working combination with that switch on. If the transformation is justified, the solver can safely discard the entire “off” branch while preserving the existence of a solution.

LockLab studied when this **model repair** is valid and how much search it saves.

| Experiment | Original search nodes | Reduced search nodes |
|---|---:|---:|
| [Certified binary reduction](research-papers/06/) | 131,071 | **0** |
| [Mixed-sign model repair](research-papers/08/) | 131,075 | **1** |
| [Experimental pigeonhole symmetry repair](solvers/frontier/#a-symmetry-repair) | 9,834,227 | **11** |

One constructed family was especially revealing. Every variable appeared with both positive and negative signs, so there were no pure literals. Both flagship solvers produced the following results on an unsatisfiable instance with **126 variables and 861 clauses**.

| Repair policy | Main search nodes |
|---|---:|
| Repairs disabled | 131,075 |
| Pure variables only | 131,075 |
| First successful repair | **3** |
| Full repair policy | **1** |

Paper 08 establishes polynomial work under the specified repair policy for this family. Under the control policy, the search tree grows exponentially. A single search node still involves computation, including probes and proof checks.

The symmetry experiment used a separate test build. At ten holes, identifying symmetries consumed 5.45 of its 5.49 seconds. Node counts and elapsed time measure different costs.

[Paper 08 · When model repair reduces search](research-papers/08/) · [Recorded experiments](research-papers/08/study-2/results.csv)

---

<a name="mathematical-claims-and-experiments"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 6. Proving that the answers are correct

**How do we know the solver is correct?**

LockLab investigated this question at several levels, from the reasoning behind a single deduction to the behavior of a running Python or C++ program. The verification work examined memory ownership, recursive execution, saved branch states and the ability of independent checkers to reject damaged evidence.

| Working paper | Contribution |
|---|---|
| [Paper 06](research-papers/06/) | Model repair verification and polynomial-time binary certification |
| [Paper 07](research-papers/07/) | Formal verification of solver reasoning and UNSAT soundness within the mathematical model |
| [Paper 08](research-papers/08/) | Mathematical analysis of search reductions through model repair |
| [Paper 09](research-papers/09/) | Production-code correspondence, execution safety and outstanding proof obligations |
| [Paper 11](research-papers/11/) | Independently checkable proof certificates for a modified Native engine |

### How compact were the proofs?

Paper 11 introduced a proof-logging build of Native. Two checkers accepted the refutations for 1,025 SATLIB and mixed UNSAT cases. The study compared added proof lines with the stored Glucose proofs.

| Measurement | Result |
|---|---:|
| Verified UNSAT proofs | 1,025 |
| Proofs shorter than the stored Glucose proofs | 1,008 |
| Percentage shorter | **98.34%** |
| LockLab total added lines | 33,775 |
| Glucose total added lines | 67,600 |
| Aggregate reduction in added lines | **50.04%** |

Proof length is one measure of the size of a mathematical argument. Verification time, computational cost and storage must be measured separately.

**[Paper 11 reproducibility addendum](research-papers/11/REPRODUCIBILITY.md)** · [Verification script](research-notes/repair-proofs/reconcile_lines.py)

A controlled replay matched all 3,583 archived line counts. The 238 extra lines in the default build were cleanup instructions after the empty clause. They leave the added-line comparison above unchanged.

[Proof scripts and data](research-notes/repair-proofs/) · [Production verification audit](research-papers/09/studies/S42/LockLab-09-Study-42.pdf)

---

<a name="benchmark-results"></a>
<a name="2-solver-benchmark-results"></a>
<a name="solver-timings"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 7. Achieving 100% benchmark coverage

The benchmark spans **23 families**, including SATLIB, random 3-SAT, parity equations, hidden structures, mixed constraints, banded formulas, pigeonhole problems and experimental inputs from the repository.

<a name="adaptive-results"></a>

### Adaptive Frontier results

The benchmark contains **2,855 records representing 2,804 distinct ordered inputs**. The direct runs used identical inputs. The latest run verified 380 assignments and 245 refutations, including 25 new projection refutations. The adaptive rows report the earlier verified search, including retries. The [160 one-clause controls](solvers/frontier/ten-methods/) are counted separately.

| Stage | SAT | UNSAT | Certified | Coverage |
|---|---:|---:|---:|---:|
| [Direct Frontier · seven methods](solvers/frontier/results/runs.csv) | 323 | 220 | 543 | 19.02% |
| [Direct Frontier · nine methods](solvers/frontier/nine-methods/) | 325 | 220 | 545 | 19.09% |
| [Direct Frontier · original method 10](solvers/frontier/ten-methods/) | 325 | 220 | 545 | 19.09% |
| [Direct Frontier · extended method 10](solvers/frontier/multi-clause/) | 380 | 245 | **625** | **21.89%** |
| Adaptive Frontier, primary run | 1,533 | 1,309 | 2,842 | 99.54% |
| After retrying 13 records | 1,537 | 1,315 | 2,852 | 99.89% |
| **After the final three checks** | **1,539** | **1,316** | **2,855** | **100%** |

<details>
<summary><strong>How archived adaptive certificates cover the remaining 2,230 records</strong></summary>

| Benchmark family | Direct | Adaptive with retries | Added SAT | Added UNSAT | Total added |
|---|---:|---:|---:|---:|---:|
| SATLIB | 0 | 2,000 | 1,000 | 1,000 | 2,000 |
| Mixed parity and random triples | 80 | 80 | 0 | 0 | 0 |
| Repository CNFs | 104 | 130 | 20 | 6 | 26 |
| Random 3-SAT, ratio 2.0 | 0 | 40 | 40 | 0 | 40 |
| Random 3-SAT, ratio 3.0 | 0 | 40 | 40 | 0 | 40 |
| Random 3-SAT, ratio 3.5 | 0 | 40 | 40 | 0 | 40 |
| Random 3-SAT, ratio 4.26 | 0 | 40 | 19 | 21 | 40 |
| Random 3-SAT, ratio 5.0 | 0 | 40 | 0 | 40 | 40 |
| Pigeonhole encodings | 1 | 5 | 0 | 4 | 4 |
| Other benchmark families | 440 | 440 | 0 | 0 | 0 |
| **Total** | **625** | **2,855** | **1,159** | **1,071** | **2,230** |

The 2,230 current direct declines represent 2,220 distinct ordered inputs. We matched these records to the previously verified adaptive run by record and input hash. The five pigeonhole encodings contain clauses wider than three literals.

</details>

<details>
<summary><strong>Run limits and independent checks</strong></summary>

All runs of the [adaptive tree](solvers/frontier/backdoor.py) retained the 4,096-leaf cap. The primary run checked elapsed time at each node against a 30-second budget, with a 60-second cutoff including verification. The first retries allowed 150 seconds with a 240-second search cutoff. The final three searches allowed 1,200 seconds each. The retries used separate verification time.

The default pipeline supplied fresh assignments for [mixed1120.cnf](experiments/hidden-links/instances/mixed1120.cnf) and [shuffled1152.cnf](experiments/hidden-links/instances/shuffled1152.cnf). A separate verifier checked all 22,796 original clauses. For nine pigeons and eight holes, the tree visited 2,461 leaves. Both drat-trim and dpr-trim accepted the 290,486-line refutation.

</details>

<a name="flagship-answers"></a>

### Flagship solver results

| Solver | Verified SAT | Verified UNSAT | Total verified | Accuracy on answers |
|---|---:|---:|---:|---:|
| Native-SCC | 1,534 | 1,308 | 2,842 | 100% |
| Unified-SCC | 1,402 | 1,159 | 2,561 | 100% |
| **Combined answers** | **2,936** | **2,467** | **5,403** | **100%** |

**Every returned flagship answer was correct on this benchmark.** The solvers agreed on all 2,561 inputs they both answered. This table counts each solver’s answer separately and excludes skipped inputs.

### Original combined benchmark reconciliation

The original study credited each record to its first source of a checked answer. It covers the same inputs as the adaptive study above. The two totals overlap completely.

| Source | SAT | UNSAT | Additional records covered |
|---|---:|---:|---:|
| Flagship solvers | 1,534 | 1,308 | 2,842 |
| Frontier | 3 | 4 | 7 |
| Supplemental Glucose3 verification | 2 | 4 | 6 |
| **Total** | **1,539** | **1,316** | **2,855** |

> **2,855 of 2,855 records have checked answers.** No benchmark records remain unresolved, and no returned flagship answers were incorrect.

The original comparison lacked proof evidence for 1,092 shared UNSAT records. Paper 11 covered 1,025 direct matches and one duplicate. The remaining 66 records represented **63 distinct formulas**. Three checkers accepted the new refutations, which contained 26,905 proof lines.

A separate Glucose3 run resolved the final six unanswered inputs. Two assignments satisfied all 22,796 clauses in the large SAT instances. An external checker verified four pigeonhole refutations.

Complete benchmark coverage establishes the recorded answers. Universal production correctness and polynomial-time solving for arbitrary 3-SAT remain separate questions.

[Original direct results](solvers/frontier/results/runs.csv) · [Benchmark data](solvers/frontier/) · [Consolidated proofs](solvers/frontier/consolidated/) · [Final six certificates](solvers/frontier/completion/)

---

<a name="run"></a>
<a name="6-code-to-reproduce-the-work"></a>
<a name="reproduce-the-work"></a>
<a name="interactive-research"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 8. Making the mathematics understandable and reproducible

LockLab includes interactive experiments, mathematical walkthroughs, proof registers, source code and independent verification scripts.

- **[Interactive guide to the solvers](https://helenristov.github.io/pnp-lab/solver-guide.html)**: architecture, 14 worked examples, a clause inspector and replays of both general solvers.
- [Step through a branch](https://helenristov.github.io/pnp-lab/branch-walkthrough.html) to see how the solver preserves alternatives.
- [Explore a learned equation](https://helenristov.github.io/pnp-lab/equation-branches.html) to see where it remains valid after a repair.
- [Browse the proof register](https://helenristov.github.io/pnp-lab/proof-register.html) to examine the evidence behind the earlier execution studies.

[Reproduce direct Frontier](solvers/frontier/multi-clause/#reproduce-the-checks) on the one-clause controls, Mixed inputs and main benchmark. [Replay the two Mixed studies](solvers/frontier/mixed-144/#reproduce-the-checks) to check all 220 decisions, including the 20 experimental results at 144 variables.

### Reproduce the worked examples

| Verification resource | Result |
|---|---:|
| Worked SAT examples | 7 |
| Worked UNSAT examples | 7 |
| Independent truth tables | 14 |
| Direct recognizer checks | 14 |
| Complete pipeline checks | 14 |
| **Successful certificate checks** | **28 / 28** |

Every worked example was also checked by enumerating all possible assignments. Horn and dual Horn have separate pairs. The matching walkthrough uses Hall’s marriage theorem to explain why a failed matching cannot certify UNSAT.

From a full checkout, run these commands with Python 3.12. The examples require no third-party packages.

```sh
python3 -BS solvers/frontier/worked-examples/verify.py
python3 -BS solvers/frontier/worked-examples/truth_tables.py
```

[Worked examples](solvers/frontier/worked-examples/) · [Run the solvers](RUNNING.md) · [Interactive research hub](https://helenristov.github.io/pnp-lab/)

---

<a name="research-achievements"></a>
<a name="research-achievements-at-a-glance"></a>
<a name="open-research-questions"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> 9. Where LockLab stands today

| Research milestone | Status |
|---|---|
| Interactive Boolean satisfiability laboratory | ✅ Published |
| 44 research notes | ✅ Published |
| 15 working papers | ✅ Published, pending independent review |
| Three principal research solvers | ✅ Implemented |
| Restricted polynomial-time guarantees | ✅ Established under stated assumptions |
| [Ten recognition methods](solvers/frontier/#the-frontier-pipeline) | ✅ Implemented and tested |
| [Graph parity plus one clause](solvers/frontier/ten-methods/) | ✅ 160/160 controls certified, up from 84/160 |
| [Mixed certification study](solvers/frontier/mixed-144/) | ✅ 220/220 verified · 200 released and 20 experimental decisions |
| 44.6× direct certification coverage | ✅ 625 records compared with 14 |
| Mathematical model repair | ✅ Demonstrated |
| Machine-checked mathematical verification | ✅ Established within verified models |
| [Exponential lower bound for narrow PR refutations of random parity systems](research-papers/12/) | ✅ Proved, pending independent review |
| [Paper 13 · Extension to all sublinear widths in the same restricted proof system](research-papers/13/) | Working paper pending independent review |
| [Paper 14 · Bounded and growing numbers of wide PR additions](research-papers/14/) | Working paper pending independent review |
| [Paper 15 · Exponential lower bound for unrestricted PR⁻ on random 3-XOR](research-papers/15/) | Working paper pending independent review |
| Independent certificate verification | ✅ Demonstrated |
| 5,403 verified flagship answers | ✅ Completed |
| [100% Adaptive Frontier coverage](#adaptive-results) | ✅ 2,855 checked records including retries |
| 100% combined benchmark coverage | ✅ Achieved |
| Universal production-code correctness | 🔬 Open |
| Universal polynomial-time 3-SAT guarantee | 🔬 Open |
| Resolution of P versus NP | 🔬 Open |

The working papers remain subject to independent academic review. The repository documents assumptions, experimental conditions and outstanding verification obligations.

[Research roadmap](ROADMAP.md) · [Supporting studies](research-supplements/) · [Evidence and open claims](research-notes/REVIEW.md)

---

## <img src="docs/section.svg" width="5" height="21" alt=""> 10. The significance of LockLab

LockLab began with a question about opening a lock. The project now explores the relationship between mathematical structure, computational effort and provable correctness.

The engineering work separates four distinct accomplishments.

1. **Finding an answer.**
2. **Proving that the answer is correct.**
3. **Proving that the algorithm is correct.**
4. **Proving that the implementation faithfully executes the algorithm.**

A fifth question continues to motivate the research.

**How much computational effort is fundamentally necessary to find that answer?**

<a name="wide-exceptions"></a>

<a name="unrestricted-pr"></a>

### Why can an easy decision require a long proof?

A solver can show that a parity system has no solution by pointing to equations that add up to $0=1$. [Paper 15’s four-equation example](research-papers/15/checks/xor_example.py) checks this certificate against the original clauses. How long is the proof if the solver must write a refutation using **propagation redundancy without new variables (PR⁻)**?

[Paper 15](research-papers/15/) proposes that with probability tending to one on random simple 4-regular 3-XOR systems, **every such refutation requires $2^{\Omega(n)}$ clause additions**. There is no limit on clause width or witness size. The proposed bound extends to proofs that delete derived clauses while retaining all original clauses and using only the input variables. It builds on Podgorski's preprint ([Zenodo 10.5281/zenodo.24883939](https://doi.org/10.5281/zenodo.24883939)), which proved the first such bound for the subsystem SPR⁻ on the same family and left PR steps of large discrepancy open.

Width counts the literals in a clause. The earlier papers limit the width of additions that cannot be justified by reverse unit propagation (RUP). RUP additions can always have any width.

| Working paper | Which wide steps does the proposed bound allow? |
|---|---|
| [12 · Narrow clauses](research-papers/12/) | Non-RUP additions have at most logarithmic width under the paper’s cutoff. |
| [13 · Sublinear width](research-papers/13/) | Any width limit $w=o(n)$ for non-RUP additions. |
| [14 · Wide exceptions](research-papers/14/) | Any fixed number $k$ of exceptions, or a growing number when $5^k(w+k+2)=o(n)$. Each occurrence counts. |
| **[15 · Theorem 1](research-papers/15/)** | **No limit on width or on how many wide clauses can be added.** |
| [15 · Theorem 2](research-papers/15/) | A stronger exponent when $w=o(n)$ and at most $K$ **distinct** non-RUP clauses exceed $w$, with $\ln(K+2)=o(n)$. |

For example, Theorem 2 allows $w=\lceil n^{0.9}\rceil$ and $K=\lfloor 2^{\sqrt n}\rfloor$. Repeating a wide clause still adds to proof length, but it uses only one slot in this exception budget.

**Scope and review.** Gaussian elimination still decides the underlying systems in polynomial time. The proposed lower bound concerns proof length and leaves P versus NP unresolved. The [internal audit](research-papers/15/LockLab-15-Audit.pdf) identifies the lemmas shared by the two proofs. The [nine finite checks](research-papers/15/#replay) exercise specific steps. Independent review remains pending.

LockLab brings these questions together in a public research project with mathematical arguments, executable software, reproducible experiments and independently checkable evidence.

---

<a name="research-references"></a>
<a name="7-research-references"></a>
<a name="8-historical-letters-of-interest"></a>

[Historical letters](archive/README-archive-9b9df7e.md#8-historical-letters-of-interest) · [Research papers](research-papers/) · [Research notes](research-notes/) · [Interactive laboratory](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Back to top](#top)

[Previous detailed README with working links](https://github.com/helenristov/pnp-lab/blob/d2367085742ddabbc0f929aae4f6e3c6dde6fadb/README.md) · [Archived Markdown](archive/README-2026-12-28-before-summary.md) · [Research archive](archive/)
