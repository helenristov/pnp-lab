# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

[Interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Benchmarks](#benchmark-results) · [Research papers](#research-papers) · [Comprehensive report](papers/LockLab-Full-Studies.pdf) · [Proof review](papers/LockLab-Notes-40-41-Review.pdf) · [Roadmap](#roadmap) · [Run the solver](#reproduce-the-work)

[Styled HTML edition (download to view)](https://github.com/helenristov/pnp-lab/blob/main/docs/LockLab-README.html) · [Previous README](https://github.com/helenristov/pnp-lab/blob/833463eea3761fb1b0b0e439f76ee1a0f8d714d6/README.md)

## <img src="docs/section.svg" alt=""> 1. Introduction to LockLab

**How much does the encoding of a Boolean formula affect the cost of solving it?** LockLab studies how SAT solvers recognize logical dependencies and parity constraints, and how those relationships affect search and proof complexity.

I started LockLab with a combination lock as an analogy for the difference between checking a proposed solution and finding one. The revised papers use standard SAT terminology. In the [interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/), each dial represents a Boolean variable, a combination is a truth assignment, and a working key is a satisfying assignment.

**Our flagship SAT solvers are [LockLab Native](solvers/fast.py) and [LockLab Native+](solvers/candidate.py).** Both build on Unified-256-Adaptive. Native speeds up the conversion of clauses into the solver’s internal representation. Native+ also tests more variables before branching on selected sparse formulas. [Run either solver](#reproduce-the-work).

**[Read the proof and prior-art review of Notes 40 and 41 (PDF)](papers/LockLab-Notes-40-41-Review.pdf)** · [Comprehensive report (307 pages)](papers/LockLab-Full-Studies.pdf)

> [!NOTE]
> **Native solved 41 of 48 dense random 3-SAT formulas (85.4%).** MiniSat solved 19 (39.6%) and Glucose solved 13 (27.1%). Each trial had one CPU second. Replacing Native’s weighted variable ranking with a simpler score cut completions to 26. [Benchmark scope and results](#benchmark-results)

**What structure can explain.** Reordering the clauses of one formula changed Native’s search from zero to **65,535 splits**. On that same formula, linear algebra grouped **262,144 candidates into 16 residual patterns**. One calculation measures how the solver searched. The other counts what the remaining clauses could distinguish. [Five key findings](#key-findings)

**P versus NP remains open.** The proofs show why preserving every solution can prevent compression even on easy formulas. Preserving only the SAT answer removes that obstacle. Finding an efficient rewrite for every input is still unresolved. The [review](papers/LockLab-Notes-40-41-Review.pdf) compares the arguments with published results. It is an AI-assisted assessment pending external peer review.

[Papers by focus area](#research-papers) · [Reproduce the studies](papers/README.md#reproduction) · [Claim review](papers/LockLab-Cross-Check.pdf) · [Review addendum](papers/REVIEW.md)

<details>
<summary><strong>🔐 Before We Learned to Speak SAT — A Translation Guide</strong></summary>

<p>Thirty research papers and a family of SAT solvers later, it seemed appropriate to learn the official vocabulary.</p>

<table><thead><tr><th>Original LockLab</th><th>Conventional SAT</th><th>What we actually meant</th></tr></thead><tbody><tr><td>Lock</td><td>Boolean formula</td><td>The problem.</td></tr>
<tr><td>Dial</td><td>Boolean variable</td><td>Something we can change.</td></tr>
<tr><td>Dial position</td><td>Truth value</td><td>Zero or one.</td></tr>
<tr><td>Combination</td><td>Truth assignment</td><td>A candidate solution.</td></tr>
<tr><td>Working key</td><td>Satisfying assignment</td><td>We’re in.</td></tr>
<tr><td>Impossible lock</td><td>Unsatisfiable formula</td><td>No amount of fiddling will help.</td></tr>
<tr><td>Safe turn</td><td>Satisfiability-preserving assignment</td><td>A decision we can justify.</td></tr>
<tr><td>Hidden gears</td><td>Logical dependencies</td><td>Things were connected all along.</td></tr>
<tr><td>Trying every combination</td><td>Exhaustive search</td><td>There goes the weekend.</td></tr>
<tr><td>Locksmith</td><td>SAT solver</td><td>Someone had to do it.</td></tr>
<tr><td>Universal master key</td><td>Polynomial-time algorithm for SAT</td><td>Still accepting applications.</td></tr>
</tbody></table>

<p><em>No physical locks were picked during this research. Several mathematical assumptions, however, did not survive testing.</em></p>
</details>

**How LockLab built its own SAT solvers.** LockLab began by testing individual techniques for reducing search. The first Unified solver combined them in one program. It applies forced assignments, solves recognized parity equations using linear algebra, and branches on the remaining choices. For example, if two variables must agree, the solver can use one decision to set both.

[Unified-256](benchmarks/unified-256/) expanded the original 128-variable limit to 256 by storing each variable set in four 64-bit words. [Unified-256-Adaptive](papers/LockLab-Note-25.pdf) added a rule for deciding when to test pairs of variables before searching. An [experimental preprocessing step](benchmarks/unified-256-rewrite/) also merges equivalent variables. LockLab benchmarked its solvers against MiniSat and Glucose to measure when these techniques save time.

### Notation and a worked example

A formula $F$ in conjunctive normal form (CNF) is a conjunction of $m$ clauses over $n$ Boolean variables. Each clause is a disjunction of literals. A literal is a variable or its negation.

$$
F=\bigwedge_{j=1}^{m} C_j,\qquad C_j=\bigvee_{\ell\in C_j}\ell,\qquad x_i\in\{0,1\}.
$$

For example, consider three clauses over three variables. The first two enforce equality between $x_1$ and $x_2$. The third requires at least one variable to be true.

$$
F=(\neg x_1\lor x_2)\land(x_1\lor\neg x_2)\land(x_1\lor x_2\lor x_3).
$$

| Concept | Notation | Interpretation |
|---|---|---|
| Truth assignment | $\alpha=(0,1,0)$ | Values appear in the order $x_1,x_2,x_3$. Here $\alpha$ violates the second clause. |
| Model | $\beta=(1,1,0),\ \beta\models F$ | All three clauses evaluate to true. |
| Model set | $\mathrm{Mod}(F)=\{(0,0,1),(1,1,0),(1,1,1)\}$ | Exactly three assignments satisfy $F$. |
| Unsatisfiability | $F\land\neg x_1\land x_2\equiv\bot$ | No assignment extends the partial assignment $x_1=0,\ x_2=1$. |
| Logical consequence | $F\models(x_1\leftrightarrow x_2)$ | Every model assigns the same value to both variables. |
| Satisfiability-preserving restriction | $\mathrm{SAT}(F)\Rightarrow\mathrm{SAT}(F\land x_1)$ | Fixing $x_1=1$ preserves two models and excludes the third. |
| Equivalence substitution | $F[x_2\leftarrow x_1]\equiv x_1\lor x_3$ | The simplified formula uses two variables. Recover the original models by setting $x_2=x_1$. |

**Why the distinction matters.** Fixing $x_1=1$ preserves satisfiability even though $F$ does not imply $x_1$. A solver can return a valid model without proving that every model makes the same choice.

<a name="benchmark-results"></a>

## <img src="docs/section.svg" alt=""> 2. Solver benchmark results

### Dense random 3-SAT · 250 variables

[Note 36](papers/LockLab-Note-36.pdf) combined the 24-case confirmation from Note 35 with 24 new seeds from the same CNFgen distribution. Each formula has 1,065 clauses. A completion required three correct trials within one CPU second each. The first panel guided this study. The second tests the result on fresh inputs from the same family.

| Solver or change | First 24 | New 24 | Combined | Completion |
|---|---:|---:|---:|---:|
| **LockLab Native** | 21 | 20 | **41/48** | **85.4%** |
| Native with simpler variable ranking | 13 | 13 | 26/48 | 54.2% |
| MiniSat 2.2 | 9 | 10 | 19/48 | 39.6% |
| Glucose 4.2 | 7 | 6 | 13/48 | 27.1% |

The combined result applies to Native. Both flagships solved 21/24 on the first panel, which also appears below. On the 80 published SATLIB holdouts all four solvers finished and MiniSat had the lowest mean time. [Note 36 code and trial logs](papers/LockLab-Note-36.zip)

### Flagship results at a glance

Each cell counts formulas solved correctly within the budget. A timeout leaves the verdict unknown. The rows overlap, so adding them would count some formulas twice.

| Test set | Native | Native+ | MiniSat 2.2 | Glucose 4.2 |
|---|---:|---:|---:|---:|
| [SATLIB · AIM follow-up](papers/aim.csv) | 656/657 | **657/657** | 657/657 | 657/657 |
| [Fresh initial panel](papers/initial.csv) | **208/208** | 207/208 | 199/208 | 197/208 |
| ↳ Published SATLIB subset | 80/80 | 80/80 | 80/80 | 80/80 |
| [Additional generated 250-variable cases](papers/confirmation.csv) | **21/24** | **21/24** | 9/24 | 7/24 |
| ↳ Satisfiable | 13/14 | 13/14 | 9/14 | 7/14 |
| ↳ Unsatisfiable | **8/10** | **8/10** | 0/10 | 0/10 |

**Where the advantage appeared.** Both flagships resolved eight of ten contradictions in the 24-case confirmation. MiniSat and Glucose timed out on all ten. Wider probing was inactive on this family. Note 36 investigates the effect of variable ranking on this distribution.

**Where it cost time.** Native+ resolved the remaining AIM case in 14.68 ms on average after we used that case to tune the probe width. On the 24 fresh sparse formulas, Native+ made fewer splits overall but took 4.3% longer on average than Native.

**How we measured it.** Note 35 required three correct trials per formula, each with one CPU second. On the 197 initial formulas all four completed, mean elapsed times were 7.19 ms for Native, 7.32 for Native+, 8.21 for MiniSat and 16.73 for Glucose. MiniSat was fastest on 108 of those 197. On the 80 published cases its mean was 2.18 ms versus 3.36 for Native. [Full methods, medians, timeout penalties and logs](papers/README.md#reproduction).

**Where the data came from.** The initial 208 comprise 80 previously unused satisfiable formulas from [UBC SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) and 128 instances generated by LockLab with CNFgen and NetworkX. These cover random and sparse 3-SAT, coloring, perfect matching and Tseitin contradictions. After replaying 12 dense cases, we tested 24 additional seeds with 250 variables and 1,065 clauses each. Replays add no new formulas. This confirmation tests the same generated distribution. Independent replication remains open.

### Solver configurations

- **[LockLab Native](solvers/)** (Unified-256-Adaptive-Native) keeps Adaptive’s search and moves clause packing into C++. It checks each returned model once.
- **[LockLab Native+](solvers/)** (Unified-256-Adaptive-Native+) raises the below-root probe limit from 1 to 16 when the sparse pair-testing rule applies.
- **[Unified-256](benchmarks/unified-256/)** is the earlier baseline for up to 256 Boolean variables. It combines propagation, parity reasoning and complete branching.
- **[Unified-256-Adaptive](papers/LockLab-Note-25.pdf)** adds conditional pairwise probing at the root. It tests joint assignments to two variables when no extracted parity equations remain and the current clause count is at most 2.5 times the number of active variables.

The **[optional equivalence substitution](benchmarks/unified-256-rewrite/)** preprocesses the formula before Adaptive runs. The tables label this configuration “with rewrite.”

### Earlier benchmark datasets and sources

| Dataset | What it tests | Source |
|---|---|---|
| UF / UUF | Random satisfiable (UF) and unsatisfiable (UUF) 3-CNF formulas. The scaling study used 999 instances with 150–250 variables. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html) |
| AIM | 48 formulas with unique models and 24 unsatisfiable formulas. All 14 additional completions in Note 25 came from AIM. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/AIM/descr.html) |
| Graph coloring | Does the graph admit a proper 3-coloring? | [SATLIB Flat](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/GCP/descr.html) supplied 1,199 formulas. LockLab encoded 200 [McKay graphs](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) and **generated** 40 additional graphs. |
| DUBOIS, PRET and PHOLE | Unsatisfiable instances from constructed contradictions, two-coloring and the pigeonhole principle. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) |
| Sparse random | 40 satisfiable random 3-CNF formulas with 200 variables and 400 clauses each. | **Generated by LockLab** for [Note 23](papers/LockLab-Note-23.pdf) |
| Parity, mixed constraints and concealed copies | Do parity constraints remain recognizable under alternative encodings? | **Generated by LockLab**. [Notes 28–30](papers/) include 160 parity and mixed controls plus seven encodings of each of 160 source instances. |
| Contradictory cycles and wheel graphs | Can the solver detect a contradiction around a ring or color a wheel with three colors? | **Generated by LockLab** for [Note 27](papers/LockLab-Note-27.pdf), 40 of each. |

The studies reuse inputs. Note 25 includes 1,199 Flat formulas among its 1,616 cases. The broader 1,776-case comparison adds 160 parity and mixed controls to that same set. [Dataset details and sampling](benchmarks/pair-testing/)

### Earlier results at a glance

| What was tested? | What changed? | Takeaway |
|---|---|---|
| [Random 3-SAT at 250 variables](benchmarks/unified-256/) | All four settings solved 200/200. Unified-256 averaged **503 ms** vs 2,203 for MiniSat and 2,782 for Glucose. | Unified-256 was fastest on 155 of 200. |
| [Pairwise probing on mixed inputs · 25](papers/LockLab-Note-25.pdf) | Adaptive solved **1,613/1,616** vs 1,599 for Unified-256. All 14 gains came from AIM. | Glucose solved 1,616 and MiniSat solved 1,615. |
| [Concealed copies · 29–30](benchmarks/unified-256-rewrite/main-summary.csv) | The rewrite raised Adaptive from 1,054 to **1,120/1,120**. | The 66 recoveries were encodings of 20 unsatisfiable instances. |
| [Broader controls · 28–30](benchmarks/unified-256-rewrite/controls-summary.csv) | Both solved 1,773/1,776. Mean time rose from 6.18 to 7.69 ms. | The rewrite cost **24.4%** extra here. |

### Note 27 · Does the rewrite help on fresh examples?

Both settings answered **80/80** correctly. Each row compares the same 40 generated inputs. Lower times are better.

| Input | Adaptive | With rewrite | Mean elapsed time change |
|---|---:|---:|---:|
| Contradictory cycles | 1.066 ms | 0.936 ms | 12% less time |
| Three-color wheel graphs | 1.790 ms | 2.755 ms | 54% more time |

The rewrite exceeded the 10% slowdown limit on coloring and gained no completions. Keep it optional. Each run uses one call per setting on each easy synthetic input. A repeat confirmed the direction of both changes. [Protocol, timing correction and raw results](benchmarks/note-27/)

<details>
<summary>How to compare the numbers and read earlier results</summary>

Compare timings **within each study**. SAT means that a model exists. UNSAT means that no model exists. A timeout leaves the decision unresolved.

- **Scaling.** All four configurations solved all 999 SATLIB UF/UUF cases across 150–250 variables. Times average each input’s median CPU time over three runs. [Full timings](benchmarks/unified-256/results/timings.csv) · [499 UNSAT proofs](benchmarks/unified-256/results/proofs.csv)
- **Notes 23–25.** Completion required three correct calls with one CPU second each. PAR-2 averages CPU time with two seconds per timeout. On Note 25, MiniSat scored 6.42 ms, Glucose 8.71, Adaptive 10.62 and Unified-256 26.57. Outside AIM, Adaptive raised cost from 8.09 to 9.65 ms. [Scores](benchmarks/unified-256-adaptive/scores.csv)
- **Notes 28–30.** Same three-call completion rule. Elapsed times average median wall times on shared finishes only. Seven representations per source instance test sensitivity to encoding. [Data and methods](benchmarks/structure-recognition/)
- **Earlier comparisons.** Pairwise probing gained 14 completions on AIM in [Note 23](papers/LockLab-Note-23.pdf) and lost one on pigeonhole formulas in [Note 24](papers/LockLab-Note-24.pdf). In the [2,160-case comparison](benchmarks/unified/competition/), 40 parity contradictions moved Unified from third to first by mean PAR-2.

- **Other results.** Pairwise probing settled all 166 non-three-colorable McKay graphs before ordinary search, but mean time across all 200 rose from 0.706 to 0.872 ms. Unified-256 timed out on the two largest PHOLE cases.

[Dataset guide and timings](benchmarks/pair-testing/) · [All eight Note 23 configurations](benchmarks/pair-testing/23-scores.csv) · [Note 24 SATLIB](benchmarks/pair-testing/24-satlib-scores.csv) · [Note 24 graphs](benchmarks/pair-testing/24-graphs-scores.csv)

</details>

## <img src="docs/section.svg" alt=""> 3. Breakthroughs and key insights

<a name="key-findings"></a>

### Five findings from the latest studies

**1. Variable choice explained the largest measured gain.** In [Note 36](papers/LockLab-Note-36.pdf), simplifying Native’s ranking cost 15 completions on the dense panel. Thirteen were unsatisfiable formulas. The ranking helped the solver establish contradictions within the time limit.

**2. Clause order and early choices changed the search.** [Note 39](papers/LockLab-Note-39.pdf) traced a 64-variable formula that took 0, 32,767 or 65,535 splits. The first repair outcome and remaining budget predicted all 128 additional orders of that single input. In a separate [Note 36 experiment](papers/LockLab-Note-36.pdf), changing just the first two value choices reduced Native’s median CPU time from 1,093 to 84 ms on one case. MiniSat took 76 ms. The targeted change did not establish a general speedup.

**3. Residual clauses can distinguish far fewer patterns than there are assignments.** For a consistent affine system $Ax=b$, let the columns of $K$ span its kernel independently and let $P$ select coordinates used by the remaining clauses. With input length $N$, [Note 39](papers/LockLab-Note-39.pdf) bounds explicit enumeration by

$$
q=\operatorname{rank}(PK),\qquad T(N)\leq \operatorname{poly}(N)\,2^q.
$$

In the example above, $2^{18}=262{,}144$ candidates projected to $2^4=16$ patterns. Sixteen checks per input recovered all 80 SAT and 80 UNSAT verdicts in the OnePair family. Preprocessing left no residual enumeration on 480 related concealed encodings. On 240 random inputs, five rounds lowered median $q$ from 150 to 133 while CPU time increased 20.6%. Fewer candidates alone do not guarantee faster solving.

**4. Exact counts can prevent compression.** In [Note 40](papers/LockLab-Note-40.pdf), a single affine representation preserving a positive total model count $M$ has minimum residual dimension

$$
q_{\min}=\lceil\log_2 M\rceil-\nu_2(M).
$$

Here $\nu_2(M)$ counts the factors of two in $M$. For $k$ clauses of the form $(x\lor y_i\lor z_i)$ with disjoint pairs, setting $x=1$ works immediately. Yet the odd count $4^k+3^k$ forces $q\geq 2k+1=n$. This rules out universal logarithmic compression under that requirement.

**5. Preserving one answer differs from preserving every model.** [Note 41](papers/LockLab-Note-41.pdf) shows that a decision-only representation with $q=0$ always exists once the verdict is known. Under the note’s explicit output and evaluation assumptions, finding an equisatisfiable rewrite with $q=O(\log N)$ in deterministic polynomial time for every 3-CNF is equivalent to P = NP. The equivalence leaves the existence question open. [Read the proof and prior-art review](papers/LockLab-Notes-40-41-Review.pdf).

### A. Mathematical structure

An all-ones assignment fails even for the satisfiable clause $\neg x_1\lor\neg x_2\lor\neg x_3$. More informative results come from identifying dependencies. In [Note 20](papers/LockLab-Note-20.pdf), six independent Boolean choices parameterized all $2^6=64$ models of a constructed instance with 209,952 variables. In [Note 21](papers/LockLab-Note-21.pdf), the 27 recovered groups remained coupled by cyclic constraints. The resulting instance had exactly 648 models. These studies used specialized constructions outside the 256-variable benchmark.

[Note 33](papers/LockLab-Note-33.pdf) separates proof length from the work a particular solver performs. In one pair, changing four literal occurrences while preserving all models raised Adaptive’s main split count from 0 to **131,071**. For the matched UNSAT formulas, shared implications let each side derive the other’s changed clauses in four steps. Reusing those clauses gives

$$
L_R(F)\le L_R(G)+4,\qquad L_R(G)\le L_R(F)+4.
$$

Here $L_R$ counts derived inferences in a shortest unrestricted DAG resolution refutation. This bounds the difference in proof lengths. Both lengths could still be large. In a separate experiment, simply reordering the same clauses changed the split count from 0 to **65,535**. The trace shows the repair checker spending its limited budget on different clauses.

### B. Solver improvements

[Note 28](papers/LockLab-Note-28.pdf) disabled one feature at a time. Removing parity recognition lost 30 completions, pairwise probing lost 14 and signed scoring lost one. The effects can overlap. Notes 29–30 showed that how a formula represents the same relationships can determine whether the solver recognizes them.

[Note 32](papers/LockLab-Note-32.pdf) found that detecting a real equality can still waste time. Selection raised completions from 76 to 80 on the OnePair panel, where four literal occurrences changed. On formulas with irrelevant equalities it increased mean time by 84.3%. Rewriting remains optional.

[Note 34](papers/LockLab-Note-34.pdf) separated engineering from search. On 656 shared completions, Native lowered mean time from 2.909 to 1.767 ms (**39.2%**) with unchanged search. The later Native+ experiment changed the search itself. Its AIM result is exploratory because that instance guided tuning.

### C. Restricted bounds and the open problem

For the [Note 9 family](papers/LockLab-Note-09.pdf) with $n=5k+1$, the specified conditional flip has exact worst-case query complexity $R(n)=2k=2(n-1)/5$. This bound concerns a single operation.

For the full decision problem, let $N$ denote input length. Suppose preprocessing costs $p(N)$ and leaves at most $2^r$ cases, each decidable in time $v(N)$. Then

$$
T(N)\le p(N)+2^r v(N),\qquad r\le c\log_2 N\implies 2^r\le N^c.
$$

With polynomial $p,v$ and fixed $c$, this would suffice if the reduction were correct and efficiently discoverable for **every** SAT and UNSAT input. No such general bound is known here.

### Why 3-SAT is NP-complete

A proposed model can be checked in time linear in the encoded formula length, so 3-SAT belongs to NP. The Cook–Levin theorem establishes NP-hardness of SAT. A polynomial-time reduction to 3-CNF preserves satisfiability using auxiliary variables. Together these facts establish NP-completeness of 3-SAT.

<a name="research-papers"></a>

## <img src="docs/section.svg" alt=""> 4. Research papers by focus area

[All papers and supporting files](papers/) · [Collected edition · 38 notes and proof review](papers/LockLab-Full-Studies.pdf) · [Review addendum](papers/REVIEW.md) · [Archive](archive/)

### A. Mathematical structure

| Paper | Question and supporting work |
| --- | --- |
| [01 · Variable complementation and the all-ones assignment](papers/LockLab-Note-01.pdf) | [Can changing variable polarities reveal a model?](experiments/algebraic/) |
| [02 · Boolean polynomial encodings of 3-CNF](papers/LockLab-Note-02.pdf) | [What can low-degree polynomial equations recover?](experiments/algebraic/) |
| [04 · Autarkies and partial assignments with extensions](papers/LockLab-Note-04.pdf) | [Can a group satisfy every clause it touches?](experiments/safe-groups/) |
| [05 · Binary implications and signed equivalence](papers/LockLab-Note-05.pdf) | [How can probes recover equalities across clauses?](experiments/hidden-links/) |
| [16 · Coordinated substitutions and elimination width](papers/LockLab-Note-16.pdf) | [When do joint substitutions expose small tables?](experiments/interfaces/) |
| [18 · Affine exception spaces and residual model counts](papers/LockLab-Note-18.pdf) | [Seven unfixed variables, 50 models and the cost of recovering a model from a pattern](experiments/exception-choices/) |
| [19 · Information lost by parity summaries](papers/LockLab-Note-19.pdf) | [Overlapping exceptions, identical equations with different models and signed branching](experiments/overlapping/) |
| [20 · Recognizing variable groups under balanced occurrences](papers/LockLab-Note-20.pdf) | [How can we recover dependent variables when all their occurrence counts match?](experiments/concealed/) |
| [21 · Counting models in a quotient constraint system](papers/LockLab-Note-21.pdf) | [Can we count models on rings or combine local choices without trying every tuple?](experiments/reductions/) |
| [29 · Encoding sensitivity under equality constraints](papers/LockLab-Note-29.pdf) | [How does concealment change recognition when the solutions are preserved?](benchmarks/structure-recognition/LockLab-29.zip) |
| [33 · Representation, resolution and search order](papers/LockLab-Note-33.pdf) | [Why can equivalent formulas require different amounts of search?](papers/LockLab-Note-33.zip) · [Execution trace](papers/LockLab-Note-33-Trace.zip) |
| [39 · What can structure tell us about SAT search?](papers/LockLab-Note-39.pdf) | [Projection](papers/LockLab-Note-39.zip) · [Hidden structure](papers/LockLab-Note-39A.zip) · [Static prediction](papers/LockLab-Note-39B.zip) · [Early observation](papers/LockLab-Note-39C.zip) |

### B. Solver improvements

| Paper | Question and supporting work |
| --- | --- |
| [03 · Forced literals under bounded probing](papers/LockLab-Note-03.pdf) | [Which trial assignments expose tractable structure?](experiments/safe-dial/) |
| [06 · Satisfiability-preserving restrictions via model repair](papers/LockLab-Note-06.pdf) | [Can a solver certify that it can discard a branch?](experiments/branch-repair/) |
| [07 · Proof search on 41 unresolved instances](papers/LockLab-Note-07.pdf) | [Why can one restriction leave work unfinished?](experiments/proof-gaps/) |
| [08 · Conditional XOR repairs and fixed query sets](papers/LockLab-Note-08.pdf) | [Can a repair depend on a few other variables?](experiments/conditional-repairs/) |
| [11 · Certifying single-variable overwrites](papers/LockLab-Note-11.pdf) | [Which proof strategies certify the remaining repairs?](experiments/one-dial/) |
| [13 · Unified inference and complete branching](papers/LockLab-Note-13.pdf) | [How do algebra, proofs and complete search work together?](benchmarks/unified/) |
| [15 · Reusing subproblems through boundary tables](papers/LockLab-Note-15.pdf) | [When does recognizing a repeated problem repay its cost?](experiments/repetition/) |
| [22 · Screening constraints before elimination](papers/LockLab-Note-22.pdf) | [How does selecting triples before elimination change the remaining work?](experiments/screening/) |
| [23 · Pairwise probing on sparse and structured formulas](papers/LockLab-Note-23.pdf) | [Which cases did the pair pass recover, and what did it cost?](benchmarks/pair-testing/23-scores.csv) |
| [24 · Search reduction versus total CPU time](papers/LockLab-Note-24.pdf) | [Do equal-size graphs benefit equally from pairwise probing?](benchmarks/pair-testing/24-graphs-scores.csv) |
| [25 · Unified-256-Adaptive on a mixed benchmark](papers/LockLab-Note-25.pdf) | [How did rule-based selection compare with learned selection?](benchmarks/unified-256-adaptive/scores.csv) |
| [27 · Equivalence substitution on cycles and wheel graphs](papers/LockLab-Note-27.pdf) | [Where does rewriting repay its cost?](benchmarks/note-27/results.csv) |
| [28 · Ablation study of structural inference in Adaptive](papers/LockLab-Note-28.pdf) | [Which features changed coverage, search effort or elapsed time?](benchmarks/structure-recognition/LockLab-28.zip) |
| [30 · Equivalence substitution and recovery of parity structure](papers/LockLab-Note-30.pdf) | [When does an equality rewrite help, and what does the proof audit establish?](benchmarks/structure-recognition/LockLab-30.zip) |
| [32 · When should a SAT solver rewrite a formula?](papers/LockLab-Note-32.pdf) | [Can a cheap equality check predict when rewriting pays off?](papers/LockLab-Note-32.zip) · [Validation](papers/LockLab-Validation.zip) |
| [34 · From Adaptive to Native and Native+](papers/LockLab-Note-34.pdf) | [What improved on external benchmarks?](papers/LockLab-External-Benchmark.zip) · [Parity analysis](papers/LockLab-Parity-Review.zip) · [AIM timeout](papers/LockLab-AIM-Timeout.zip) |
| [35 · Do the flagship solvers generalize?](papers/LockLab-Note-35.pdf) | [How did both solvers perform on fresh SATLIB and generated inputs?](papers/LockLab-Fresh-Benchmark.zip) |
| [36 · What gives LockLab Native its advantage?](papers/LockLab-Note-36.pdf) | [Variable ranking, value order and the MiniSat comparison](papers/LockLab-Note-36.zip) |

### C. Bounds and proof complexity

| Paper | Question and supporting work |
| --- | --- |
| [09 · Exact query complexity for a restricted repair family](papers/LockLab-Note-09.pdf) | [How many queries are necessary in the worst case?](experiments/safe-turns/) |
| [10 · Description length versus discovery of model repairs](papers/LockLab-Note-10.pdf) | [Can finding a short repair encode the original problem?](experiments/compact-repairs/) |
| [12 · Decision-tree depth for overwrite certificates](papers/LockLab-Note-12.pdf) | [How far must split-and-propagate proofs go?](experiments/depth/) |
| [14 · Rank bounds for reductions to 2-SAT](papers/LockLab-Note-14.pdf) | [Can rank bound the decisions needed to reduce a formula to 2-SAT?](experiments/choices/) |
| [17 · Model recovery and the proof cost of substitution](papers/LockLab-Note-17.pdf) | [Can global recovery cost less than certifying a local change?](experiments/safe-moves/) |
| [26 · Internal audit of the resolution separation](papers/LockLab-Note-26.pdf) | [Scripts, proof snapshots and reviewer checklist](papers/LockLab-26.zip) |
| [40 · Limits of residual projection in SAT](papers/LockLab-Note-40.pdf) | [Count and solution-set bounds](papers/LockLab-Note-40.zip) |
| [41 · Satisfiability and logarithmic residual dimension](papers/LockLab-Note-41.pdf) | [Decision-only rewrites and later assignments](papers/LockLab-Note-41.zip) |
| [Proof and prior-art review · Notes 40 and 41](papers/LockLab-Notes-40-41-Review.pdf) | [Verification code and results](papers/LockLab-Notes-40-41-Review.zip) · AI-assisted review, external review pending |

[Proofs and downloads for Notes 20–22](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md#full-study-packages-and-proofs) · [Research synopsis](SYNOPSIS.md)

### What the proof audit established

The [Notes 40–41 review](papers/LockLab-Notes-40-41-Review.pdf) found no mathematical error under the stated assumptions. It connects the geometry to Fourier dimension and the assumptions theorem to common equivalence. The paired examples illustrate the difference between counts, model sets and decisions. Priority is unestablished.

[Note 26](papers/LockLab-Note-26.pdf) checked 12 arithmetic implications and 18,944 formula–substitution pairs. The proposed separation in Notes 17–19 concerns the length of resolution proofs certifying small substitutions under specific expansion and girth assumptions. It remains under review. Note 29 uses binary equivalence clauses that violate the construction’s assumptions, so those benchmarks cannot establish the separation. Note 31 remains reserved for independent review.

<a name="roadmap"></a>

### Research roadmap

1. **Solver.** Test when the cost of wider probing or rewriting pays off on unseen sparse families.
2. **Replication.** Repeat the dense comparison with independently chosen inputs, multiple time limits and different hardware.
3. **Proof.** Review the assumptions in Notes 17–19 independently and look for counterexamples. The experiments supply no polynomial bound for general 3-SAT. **P versus NP remains open.**

[Full research roadmap](ROADMAP.md)

<a name="how-unified-works"></a>

## <img src="docs/section.svg" alt=""> 5. How the Unified solver works

[Unified-256](benchmarks/unified-256/) represents variable sets with four 64-bit words. Its main operations are

1. **Propagation.** Apply forced assignments and detect falsified clauses.
2. **Parity reasoning.** Represent recognized XOR constraints as $Ax=b$ over $\mathbb F_2$. For example, $x_1\oplus x_2\oplus x_3=1$ requires an odd number of true variables.
3. **Branching and repair.** Score candidate literals using their signs. Discard a branch when a repair argument establishes that the remaining branch preserves satisfiability. Otherwise retain both alternatives.
4. **Verification.** Check a returned assignment against the original clauses. A complete search can still require exponential time.

Adaptive’s pairwise probes and the [optional rewrite](benchmarks/unified-256-rewrite/) have different roles. In the introductory example, probing can rule out the pair $(0,1)$. Equivalence substitution uses the stronger conclusion $F\models(x_1\leftrightarrow x_2)$ to eliminate a variable and reconstruct its value afterward.

Both flagships use this search engine. Native packs positive and negative literals into bit masks before search. Native+ widens probing below the root when the pair-testing rule applies, no parity equations were extracted and the clause count is at most 2.5 times the active variable count. Neither version calls MiniSat or Glucose. [Source and supported inputs](solvers/).

<a name="reproduce-the-work"></a>

## <img src="docs/section.svg" alt=""> 6. Code to reproduce the work

Use Linux or WSL with Python 3.12, matching Python development headers and g++ with C++17 support. The two flagship commands compile in temporary directories. The final command verifies the study packages and recomputes the headline counts from saved trials.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python -B solvers/solve.py --solver native solvers/examples/sat.cnf
python -B solvers/solve.py --solver native-plus solvers/examples/unsat.cnf
python -B papers/check.py
```

[Reproduce the studies](papers/README.md#reproduction) · [Run your own formula](solvers/) · [Inspect the benchmark code](papers/bench.py)

For earlier Unified experiments, continue from the repository root.

```sh
python -B benchmarks/pair-testing/check.py
python -B benchmarks/unified-256-adaptive/check.py
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/cross256.cnf --trace
python -B benchmarks/unified-256/certify.py
```

For Note 26, extract the [audit package](papers/LockLab-26.zip) and follow its README. To verify Note 27 from the repository root, run

```sh
(cd benchmarks/note-27 && python -B check.py)
```

[Note 27 instructions](benchmarks/note-27/) · [Notes 28–30](benchmarks/structure-recognition/) · [Running guide](RUNNING.md)

<a name="research-references"></a>

## <img src="docs/section.svg" alt=""> 7. Research references

- [Sanyal, Proposition 2.7](https://arxiv.org/pdf/1407.3500) and [Chistopolskaya and Podolskii, Theorem 6](https://arxiv.org/pdf/1810.08668) cover parity queries, Fourier dimension and divisibility.
- [Liberatore, Theorems 1–2](https://arxiv.org/pdf/2006.11152) relates common equivalence to agreement under additional assumptions.
- [CNFgen](https://cnfgen.readthedocs.io/) and [NetworkX](https://networkx.org/) generated the new random and graph instances. [PySAT](https://pysathq.github.io/) provided the comparison solvers. [Versions and methods](papers/LockLab-Note-35.pdf).
- [UBC SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) supplies UF/UUF, AIM, Flat, DUBOIS, PRET and PHOLE. See [the dataset guide](benchmarks/pair-testing/) for sample sizes, encodings and exclusions.
- [Brendan McKay’s graph collection](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) supplies the connected nine-vertex graphs in Note 24.
- Xu, Hutter, Hoos and Leyton-Brown, [SATzilla — Portfolio-based Algorithm Selection for SAT](https://new.aaai.org/Library/JAIR/Vol32/jair32-014.php).

<details>
<summary>Full bibliography by topic, from restrictions to proof complexity</summary>

### Safe choices and repairs

The first five entries follow the bibliography in [Note 06](papers/LockLab-Note-06.pdf#page=7). A useful starting point is the distinction between **what must hold** in every solution and **what can safely be imposed** while preserving a solution.

1. Gwynne and Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529) (2013 preprint revision). Definition 4.3 gives the hierarchy behind unit propagation and failed-literal elimination, the two levels tested here.
2. Buss and Thapen, [DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400) (2021). Definitions 1.12 and 1.13 formalize how a witness can justify adding a constraint without changing whether a solution exists.
3. Heule, Kiesl and Biere, [Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf) (2019). Explains how to search for evidence that a branch can be discarded and how to check a residual clause by assuming its negation.
4. Anders, Codel and Heule, [Simplify, Order, Break, Repeat](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4) (2026). Section 2.1 interprets a substitution as a repair for assignments violating a new constraint. Our level-2 test allows stronger contradiction checks than ordinary unit propagation.
5. Bonacina, Bonet, Kolokolova and Lauria, [Conditional Autarkies: Hard Formulas Made Easy](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8) (2026). Section 2.1 distinguishes ordinary and conditional autarkies. The direct-satisfaction comparison in Note 06 uses ordinary autarkies.
6. Bordeaux, Cadoli and Mancini, [A Unifying Framework for Structural Properties of CSPs: Definitions, Complexity, Tractability](https://www.microsoft.com/en-us/research/publication/a-unifying-framework-for-structural-properties-of-csps-definitions-complexity-tractability/) (2008). The definition of *fixability* explains the single-variable case where all other bits can stay unchanged.
7. Kullmann and Marques-Silva, [Computing maximal autarkies with few and simple oracle queries](https://arxiv.org/abs/1505.02371) (2015). Background for the partial assignments that satisfy every clause they touch in Notes 04 and 07.
8. Heule, Kiesl and Biere, [Short Proofs Without New Variables](https://www.cs.cmu.edu/~mheule/publications/spr.pdf). How a witness can justify an extra constraint while preserving satisfiability. Note 08 tests a particular family of conditional changes.

### Compact repairs and single-variable proofs

- Moser and Scheder, [A Full Derandomization of Schöning’s k-SAT Algorithm](https://page.math.tu-berlin.de/~felsner/SemWS17-18/k-sat-Moser-Scheder.pdf). Searching within a bounded distance of a given assignment.
- Ginsberg, Parkes and Roy, [Supermodels and Robustness](https://cdn.aaai.org/AAAI/1998/AAAI98-047.pdf). Repairing small changes to a satisfying assignment.
- Dubois and Dequen, [A backbone-search heuristic for efficient solving of hard 3-SAT formulae](https://ijcai.org/proceedings/2001/35). Literals shared by all solutions.
- Pollitt et al., [Revisiting Clause Vivification](https://www.cs.cmu.edu/~mheule/publications/PoS25-viv.pdf). Proving that some literals can be dropped from a clause.
- Heule and van Maaren, [March_dl](https://www.cs.utexas.edu/~marijn/publications/JSAT2_3_Heule.pdf). Heuristics for selecting a variable to split on.
- Illinois CS 473, [SAT self-reduction](https://courses.grainger.illinois.edu/cs473/sp2011/Lectures/24_notes.pdf#page=7). Recovering a satisfying assignment with repeated decision queries.

### Decision trees and information

- Buhrman and de Wolf, [Complexity Measures and Decision Tree Complexity](https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf). How to count adaptive queries independently of the computation between them.
- Stanford EE276, [Entropy, Relative Entropy, and Mutual Information](https://web.stanford.edu/class/ee276/files/previous_notes/lecture_2.pdf). Background for the average information content of a flip pattern.
- Akshay et al., [What’s hard about Boolean Functional Synthesis](https://arxiv.org/abs/1804.05507). How to construct Boolean outputs that satisfy a relation on inputs.

### Probing, groups and hidden links

- Aspvall, Plass and Tarjan, [A Linear-Time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf) (1979). The implication graph behind the short-clause test in Notes 01, 04 and 05.
- Williams, Gomes and Selman, [On the connections between backdoors, restarts, and heavy-tailedness in combinatorial search](https://www.cs.cornell.edu/gomes/papers/sat03.pdf) (2003). Why assigning a few variables can expose a much easier remainder.
- Dechter, [Bucket elimination: A unifying framework for reasoning](https://ics.uci.edu/~dechter/publications/r76A.pdf) (1999). Background for the exact table elimination in Note 03 and its dependence on width.
- Heule and van Maaren, [Effective Incorporation of Double Look-Ahead Procedures](https://www.cs.cmu.edu/~mheule/publications/doublelook.pdf) (2007) and [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05_lah.pdf#page=22) (2009). Additional trial assignments and the use of autarkies in SAT search.
- Biere, Järvisalo and Kiesl, [Preprocessing in SAT Solving](https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf) (2021). Probing and substitution of equivalent literals, as used in Note 05.
- Soos and Bryant, [Proof Generation for CDCL Solvers Using Gauss-Jordan Elimination](https://arxiv.org/abs/2304.04292) (2023). Reasoning about XOR constraints in SAT solvers.
- Easley and Kleinberg, [Positive and Negative Relationships](https://courses.cit.cornell.edu/info204_2007sp/balance.pdf). Structural balance in signed graphs, useful for understanding the agreement and disagreement patterns in Note 04.

### Algebra and proof complexity

- Henshall, Schachte, Søndergaard and Whiting, [An Algorithm for Affine Approximation of Binary Decision Diagrams](https://cjtcs.cs.uchicago.edu/articles/CATS2009/8/contents.html) (2010). Extracting linear consequences of a Boolean function.
- Hall, [On Representatives of Subsets](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) (1935). The matching criterion behind the construction in Note 01.
- Ben-Sasson and Wigderson, [Short Proofs Are Narrow—Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf) (2001). How the width of clauses constrains resolution proofs.
- Clegg, Edmonds and Impagliazzo, [Using the Groebner Basis Algorithm to Find Proofs of Unsatisfiability](https://www.cse.yorku.ca/~jeff/research/proof_systems/grobner.pdf) (1996). Polynomial reasoning about unsatisfiable formulas, the background for Note 02.
- Alekhnovich and Razborov, [Lower Bounds for Polynomial Calculus: Nonbinomial Case](https://www.mathnet.ru/eng/tm403) (2003), and Razborov, [Propositional proof complexity](https://ems.press/books/standalone/262/5184) (2023). Why bounds on specific proof systems leave the general P versus NP question open.

### Graph structure and proof depth

- Itsykson, Riazanov and Smirnov, [Tight Bounds for Tseitin Formulas](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2022.6) (2022). How the structure of a parity graph affects proof size in specific proof systems. Note 12 gives a separate argument for the lab’s split trees.
- Allender, Chen, Lou, Papakonstantinou and Tang, [Width-Parameterized SAT: Time-Space Tradeoffs](https://theoryofcomputing.org/articles/v010a012/v010a012.pdf) (2014). How decomposing a graph can help a SAT solver. The related [separator argument](experiments/depth/proofs.md#6-a-sufficient-condition-for-finding-shallow-proofs) bounds the depth for a restricted class of instances.

### Complexity, search and decision

- Har-Peled, [NP Completeness I, Theorem 1.3.2](https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf). The 3-SAT result used in the [specified-turn reduction](experiments/safe-turns/supplement.md).
- Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/). The formal problem statement and the role of NP-completeness.
- Trevisan, [Computational Complexity, `2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14), and Aspnes, [Notes on Computational Complexity Theory, `5.3.1](https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf#page=52). How to reduce SAT to 3-SAT and recover a model from a decision procedure.
- Impagliazzo and Paturi, [On the Complexity of k-SAT](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/ImpagliazzoPaturi_2001_jcss.pdf) (2001), and [ETH for problems beyond 3-SAT](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf). The Exponential Time Hypothesis and what a faster exponential algorithm would establish.

### Rank, repeated work and proof limits

The mathematical appendices for [Note 14](experiments/choices/PROOFS.md), [Note 15](experiments/repetition/PROOFS.md), [Note 16](experiments/interfaces/PROOFS.md) and [Note 17](experiments/safe-moves/PROOFS.md) give the assumptions, arguments and full study bibliographies.

- Nishimura, Ragde and Szeider, [Detecting Backdoor Sets with Respect to Horn and Binary Clauses](https://ac.tuwien.ac.at/files/pub/nishimura-ragde-szeider-2004.pdf), and Meesum et al., [Rank Vertex Cover as a Natural Problem for Algebraic Compression](https://arxiv.org/abs/1705.02822). Related measures for reducing a search to a tractable residual problem.
- Van Bremen et al., [Symmetric Component Caching for Model Counting on Combinatorial Instances](https://www.cs.toronto.edu/~meel/Papers/aaai21-bdsrm.pdf). Matching equivalent subproblems before reusing results.
- Szeider, [Homomorphisms of Conjunctive Normal Forms](https://ac.tuwien.ac.at/files/pub/szeider-2003.pdf), and Gogate and Dechter, [A Complete Anytime Algorithm for Treewidth](https://arxiv.org/abs/1207.4109). Clause maps and bounds on elimination width.
- Eén and Biere, [Effective Preprocessing in SAT Through Variable and Clause Elimination](https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf), and [CadiBack](https://drops.dagstuhl.de/storage/00lipics/lipics-vol271-sat2023/LIPIcs.SAT.2023.3/LIPIcs.SAT.2023.3.pdf). Variable elimination and identifying bits fixed in every model.
- Pudlák, Scheder and Talebanfard, [Tighter Hard Instances for PPSZ](https://drops.dagstuhl.de/storage/00lipics/lipics-vol080-icalp2017/LIPIcs.ICALP.2017.85/LIPIcs.ICALP.2017.85.pdf), and Heule, Kiesl and Biere, [Strong Extension-Free Proof Systems](https://pubmed.ncbi.nlm.nih.gov/32226181/). Related examples of limited reasoning and other ways to certify reductions.

### Exception patterns and signed branching

The [Note 18 derivations](experiments/exception-choices/THEORY.md) address the cost of describing and recovering models. [Note 19](experiments/overlapping/THEORY.md) studies what a solver loses when it sees only the parity summary.

- Sayir, [Binary Linear Codes over the Erasure Channel](https://kc-sigproc-dev.eng.cam.ac.uk/wp-content/uploads/sites/14/2025/03/cod1.pdf), pp. 7–8. A known set of erased positions makes linear decoding possible.
- Moore and Robson, [Hard Tiling Problems with Simple Tiles](https://arxiv.org/abs/math/0003039) (2001). The monotone one-in-three problem used in the fixed-pattern reduction.
- Heule and van Maaren, [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05-lah.pdf), second edition of the Handbook of Satisfiability (2021), Chapter 5. Complementary literal weights inform the signed branching experiment.
- Feldman, Perkins and Vempala, [On the Complexity of Random Satisfiability Problems with Planted Solutions](https://arxiv.org/abs/1311.4821) (2018 revision). Background for the planted distribution. Note 19 studies a restricted observation model and accepts any model.

### Hidden groups, NAE rules and screening

The full bibliographies are in the appendices for [Note 20](experiments/concealed/THEORY.md#references), [Note 21](experiments/reductions/THEORY.md#sources-and-prior-work) and [Note 22](experiments/screening/THEORY.md#sources).

- Darmann and Döcker, [On a simple hard variant of Not-All-Equal 3-Sat](https://doi.org/10.1016/j.tcs.2020.02.010), [Theorem 2 in the preprint](https://arxiv.org/abs/1908.04198). The restricted NP-complete problem used to test what can remain after grouping.
- Lagniez, Lonca and Marquis, [Improving Model Counting by Leveraging Definability](https://ijcai.org/proceedings/2016/112). Recovering variables from a smaller set of coordinates.
- Stanley, [Enumerative Combinatorics, volume 1](https://www.ms.uky.edu/~sohum/putnam/enu_comb_stanley.pdf), `4.7. Counting walks with transfer matrices.
- Gaspers and Szeider, [Backdoors to Satisfaction](https://arxiv.org/abs/1110.6387), and Dreier, Ordyniak and Szeider, [SAT backdoors — Depth beats size](https://doi.org/10.1016/j.jcss.2024.103520). How fixing a set of variables can expose a tractable problem.
- Radicchi et al., [Defining and identifying communities in networks](https://arxiv.org/abs/cond-mat/0309488). Counting triangles around edges, the idea behind the support score.
- Aspvall, Plass and Tarjan, [A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://doi.org/10.1016/0020-0190(79)90002-4). The implication graph used for 2-SAT.
- Kane and Watanabe, [A short implicant of CNFs with relatively many satisfying assignments](https://eccc.weizmann.ac.il/report/2013/176/). Partial assignments that guarantee a formula holds.
- Selman, Kautz and Cohen, [Noise strategies for improving local search](https://cdn.aaai.org/AAAI/1994/AAAI94-051.pdf). Background for the random-walk comparison.

</details>

<a name="historical-letters"></a>

## <img src="docs/section.svg" alt=""> 8. Historical letters of interest

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The SAT analogue is exhaustive enumeration of up to $2^n$ assignments. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a cryptographic key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
