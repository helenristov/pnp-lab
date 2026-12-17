# LockLab

[Try the lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Benchmarks](#benchmark-results) · [Notes 01–30](#research-papers) · [Roadmap](#roadmap) · [Run the solver](#reproduce-the-work) · [Previous README](archive/README-before-notes-26-27-ee37922.md)

## 1. Introduction to LockLab

LockLab studies how the way we express a Boolean satisfiability (SAT) problem affects a solver’s ability to recognize structure and avoid unnecessary search.

**A note on terminology.** I started with a lock analogy to make the difference between checking a solution and finding one easier to see. I’ll rewrite the research notes to use more conventional SAT terminology. In the meantime, here’s how to read the language used in the [interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) and earlier papers.

**Reading the notation.** In this three-variable example, $1$ means true, $0$ means false, $\neg$ means NOT, $\lor$ means OR and $\land$ means AND. The first two clauses require $x_1$ and $x_2$ to agree. The last clause requires at least one of $x_1,x_2,x_3$ to be true.

$$
F=(\neg x_1\lor x_2)\land(x_1\lor\neg x_2)\land(x_1\lor x_2\lor x_3)
$$

| In the lab | In SAT research | Example notation |
|---|---|---|
| Lock | A SAT instance expressed as a Boolean formula | $F=C_1\land C_2\land C_3$ requires all three clauses to hold. |
| Dial | A Boolean variable | $x_1\in\{0,1\}$ means the first variable can take either value. |
| Rule | A clause is an OR of literals. Each literal is a variable or its negation. | $C_1=(\neg x_1\lor x_2)$ says that if $x_1=1$, then $x_2=1$. |
| Combination | A truth assignment, valid or invalid | $\alpha=(0,1,0)$ lists values in variable order. It violates $C_2$, so $\alpha\nvDash F$. |
| Working key | A satisfying assignment, also called a model | $\beta=(1,1,0)$ satisfies every clause, written $\beta\models F$. |
| Impossible lock | An unsatisfiable formula (UNSAT) | Adding conflicting requirements gives $G=F\land x_1\land\neg x_1$. Then $G\equiv\bot$, where $\bot$ means false. |
| Safe turn | A choice that preserves at least one solution if one exists | $\mathrm{SAT}(F)\Rightarrow\mathrm{SAT}(F\land x_1)$. Setting $x_1=1$ keeps the model $\beta$. |
| Linked dials | Variables that agree or have opposite values in every model | $F\models(x_1\leftrightarrow x_2)$ means every model of $F$ makes the two values equal. |
| Pair testing | Pairwise probing checks whether two settings together force a contradiction | $F\land\neg x_1\land x_2\models\bot$ rules out the pair $(0,1)$ regardless of $x_3$. |
| Equality rewrite | Substitution of an equivalent variable | $F[x_2\leftarrow x_1]\equiv x_1\lor x_3$. Replace $x_2$ with $x_1$ and simplify. |

**One example in both vocabularies.** The lab’s 12-dial lock has 16 rules and one working key. In SAT terms, the formula has 12 variables, 16 clauses and exactly one satisfying assignment among $2^{12}=4{,}096$ possibilities. The clause $x_1 \lor \neg x_2 \lor x_3$ is false only when the first three variables are `010`. That rules out all $2^9=512$ assignments with that prefix.

Checking a proposed assignment takes at most three literal tests per clause. Finding a satisfying assignment or proving none exists can take exponentially many steps with our solver. **P versus NP remains open.**

> **[Read the comprehensive review report (PDF)](papers/LockLab-Cross-Check.pdf)**  
> The report evaluates 126 claims across Notes 01–25 and 28–30. Two later additions are the [Note 26 proof audit](papers/LockLab-26.pdf) and [Note 27 benchmark pilot](benchmarks/note-27/). Both await independent review or replication.

<a name="benchmark-results"></a>

## 2. Solver benchmark results

### Which solver is which?

- **[Unified-256](benchmarks/unified-256/)** is the default. The 256 is the maximum number of on/off dials, so a 200-variable lock has a 200-bit key. The solver uses forced settings and odd/even relationships between dials to narrow the search, then tries the remaining choices.
- **[Unified-256-Adaptive](benchmarks/unified-256-adaptive/)** uses the same engine and adds a fixed rule for testing pairs of dials before search. It runs this check when no extracted equations remain and there are at most 2.5 clauses per used variable. If setting two dials to `01` forces a contradiction, the solver can discard every key with that pair set to `01`. The extra checks take time.

The **[optional equality rewrite](benchmarks/unified-256-rewrite/)** combines dials that must agree or take opposite values. In the tables, “with rewrite” means this extra step runs before Adaptive.

### What datasets did we use?

| Dataset | What it tests | Source |
|---|---|---|
| UF / UUF | Random three-literal rules with a working key (UF) or none (UUF). The scaling study used 999 formulas with 150–250 variables. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html) |
| AIM | 72 constructed locks with exactly one key or none. All 14 extra completions in Note 25 came from this set. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/AIM/descr.html) |
| Graph coloring | Can neighboring vertices always get different colors using just three colors? | [SATLIB Flat](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/GCP/descr.html) supplied 1,199 formulas. LockLab encoded 200 [McKay graphs](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) and **generated** 40 additional graphs. |
| DUBOIS, PRET and PHOLE | Impossible puzzles involving contradictory rules, two-coloring or more pigeons than holes. | [SATLIB at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) |
| Sparse random | 40 locks with relatively few rules per dial. All had working keys. | **Generated by LockLab** for [Note 23](benchmarks/pair-testing/Note-23.md) |
| Parity, mixed rules and concealed copies | Can the solver recognize odd/even relationships when other rules or copies of dials obscure them? | **Generated by LockLab**. [Notes 28–30](benchmarks/structure-recognition/) include 160 parity and mixed controls plus seven encodings of each of 160 source locks. |
| Contradictory cycles and wheel graphs | Can the solver detect a contradiction around a ring or color a wheel with three colors? | **Generated by LockLab** for [Note 27](benchmarks/note-27/), 40 of each. |

The studies reuse inputs. Note 25 includes 1,199 Flat formulas among its 1,616 cases. The broader 1,776-case comparison adds 160 parity and mixed controls to that same set. [Dataset details and sampling](benchmarks/pair-testing/)

### Results at a glance

| What was tested? | What changed? | Takeaway |
|---|---|---|
| [Random 3-SAT at 250 variables](benchmarks/unified-256/) | All four settings solved 200/200. Unified-256 averaged **503 ms** vs 2,203 for MiniSat and 2,782 for Glucose. | Unified-256 was fastest on 155 of 200. |
| [Pair testing on mixed inputs · 25](benchmarks/unified-256-adaptive/) | Adaptive solved **1,613/1,616** vs 1,599 for Unified-256. All 14 gains came from AIM. | Glucose solved 1,616 and MiniSat solved 1,615. |
| [Concealed copies · 29–30](benchmarks/unified-256-rewrite/main-summary.csv) | The rewrite raised Adaptive from 1,054 to **1,120/1,120**. | The 66 recoveries were encodings of 20 impossible locks. |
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

Compare times **within each study**. A timeout leaves the answer unknown. SAT means a working key exists. UNSAT means none exists.

- **Scaling.** All four configurations solved all 999 SATLIB UF/UUF cases across 150–250 variables. Times average each input’s median CPU time over three runs. [Full timings](benchmarks/unified-256/results/timings.csv) · [499 UNSAT proofs](benchmarks/unified-256/results/proofs.csv)
- **Notes 23–25.** Completion required three correct calls with one CPU second each. PAR-2 averages CPU time with two seconds per timeout. On Note 25, MiniSat scored 6.42 ms, Glucose 8.71, Adaptive 10.62 and Unified-256 26.57. Outside AIM, Adaptive raised cost from 8.09 to 9.65 ms. [Scores](benchmarks/unified-256-adaptive/scores.csv)
- **Notes 28–30.** Same three-call completion rule. Elapsed times average median wall times on shared finishes only. Seven representations per lock test sensitivity to encoding. [Data and methods](benchmarks/structure-recognition/)
- **Earlier comparisons.** Pair testing gained 14 completions on AIM in [Note 23](benchmarks/pair-testing/Note-23.md) and lost one on pigeonhole formulas in [Note 24](benchmarks/pair-testing/Note-24.md). In the [2,160-case comparison](benchmarks/unified/competition/), 40 parity contradictions moved Unified from third to first by mean PAR-2.

- **Other results.** Pair testing settled all 166 impossible McKay graphs before ordinary search, but mean time across all 200 rose from 0.706 to 0.872 ms. Unified-256 timed out on the two largest PHOLE cases.

[Dataset guide and timings](benchmarks/pair-testing/) · [All eight Note 23 configurations](benchmarks/pair-testing/23-scores.csv) · [Note 24 SATLIB](benchmarks/pair-testing/24-satlib-scores.csv) · [Note 24 graphs](benchmarks/pair-testing/24-graphs-scores.csv)

</details>

## 3. Breakthroughs and key insights

### A. Mathematical structure

Setting every dial to one fails in general. A useful shortcut is to discover which dials must move together. In [Note 20](experiments/concealed/), 209,952 dials reduced to six choices and 64 keys. In [Note 21](experiments/reductions/), recovering 27 groups still left links between them. Accounting for the ring of links gave exactly 648 keys. These are specialized constructions.

### B. Solver improvements

[Note 28](papers/LockLab-28.md) disabled one feature at a time. Removing parity recognition lost 30 completions, pair testing lost 14 and signed scoring lost one. The effects can overlap. Notes 29–30 showed that how a formula represents the same relationships can determine whether the solver recognizes them.

### C. Establishing bounds for P = NP

On the [Note 9 family](papers/Safe-Turn-Bounds.pdf), the specified conditional flip needs exactly $R(n)=2(n-1)/5$ readings in the worst case for $n=5k+1$. This measures one operation. For a whole solver, let $N$ be input length and $r$ the remaining Boolean choices after polynomial-time preprocessing.

$$
T(N)\le p(N)+2^r v(N),\qquad r\le c\log_2 N\implies 2^r\le N^c.
$$

With polynomial $p,v$ and fixed $c$, this would suffice if the reduction were correct and efficiently discoverable for **every** SAT and UNSAT input. No such general bound is known here.

### Why 3-SAT is NP-complete

A key is checkable in polynomial time. Cook–Levin reduces every problem in NP to SAT, and auxiliary variables convert SAT to 3-SAT with polynomial growth while preserving satisfiability. A polynomial-time algorithm deciding every 3-SAT instance would prove **P = NP**. Benchmark wins and limits on specific proof rules leave the general question open.

<a name="research-papers"></a>

## 4. Research papers by focus area

Select a paper on the left or its supporting work on the right.

### A. Mathematical structure

| Paper | Question and supporting work |
| --- | --- |
| [01 · All-ones orientation](papers/All-Ones-Orientation.pdf) | [Can relabeling the dials reveal a key?](experiments/algebraic/) |
| [02 · Algebraic lock](papers/Algebraic-Lock.pdf) | [What can low-degree polynomial equations recover?](experiments/algebraic/) |
| [04 · Safe groups](papers/Safe-Groups.pdf) | [Can a group satisfy every rule it touches?](experiments/safe-groups/) |
| [05 · Hidden links](papers/Hidden-Links.pdf) | [How can probes recover equalities across clauses?](experiments/hidden-links/) |
| [16 · Coordinated reductions](papers/LockLab-Coordinated-Reductions.pdf) | [When do joint substitutions expose small tables?](experiments/interfaces/) |
| [18 · Many exceptions, few choices?](papers/LockLab-Exception-Choices.pdf) | [Seven unfixed dials, 50 keys and the cost of recovering a key from a pattern](experiments/exception-choices/) |
| [19 · What parity leaves out](papers/LockLab-Overlapping.pdf) | [Overlapping exceptions, identical equations with different keys and signed branching](experiments/overlapping/) |
| [20 · Finding hidden groups of dials](papers/LockLab-Concealed.pdf) | [How can we recover linked dials when all their occurrence counts match?](experiments/concealed/) |
| [21 · What survives between groups?](papers/LockLab-Reductions.pdf) | [Can we count keys on rings or combine local choices without trying every tuple?](experiments/reductions/) |
| [29 · Same lock, different clues](papers/LockLab-29.pdf) | [How does concealment change recognition when the solutions are preserved?](benchmarks/structure-recognition/LockLab-29.zip) |

### B. Solver improvements

| Paper | Question and supporting work |
| --- | --- |
| [03 · One safe dial](papers/One-Safe-Dial.pdf) | [Which trial assignments expose tractable structure?](experiments/safe-dial/) |
| [06 · Finding safe choices](papers/Branch-Repair.pdf) | [Can a solver certify that it can discard a branch?](experiments/branch-repair/) |
| [07 · Where the 41 locks stalled](papers/Examining-41-Locks.pdf) | [Why can one safe move leave work unfinished?](experiments/proof-gaps/) |
| [08 · One safe turn](papers/One-Safe-Turn.pdf) | [Can a repair depend on a few other dials?](experiments/conditional-repairs/) |
| [11 · The 130 missed repairs](papers/The-130-Missed-Repairs.pdf) | [Which proof strategies recover missed turns?](experiments/one-dial/) |
| [13 · LockLab Unified](papers/LockLab-Unified.pdf) | [How do algebra, proofs and complete search work together?](benchmarks/unified/) |
| [15 · Repeated subproblems](papers/LockLab-Repeated-Subproblems.pdf) | [When does recognizing a repeated problem repay its cost?](experiments/repetition/) |
| [22 · Which equations should wait?](papers/LockLab-Screening.pdf) | [How does selecting triples before elimination change the remaining work?](experiments/screening/) |
| [23 · When does pair testing pay?](benchmarks/pair-testing/Note-23.md) | [Which cases did the pair pass recover, and what did it cost?](benchmarks/pair-testing/23-scores.csv) |
| [24 · Automatic selection](benchmarks/pair-testing/Note-24.md) | [Do equal-size graphs benefit equally from pair testing?](benchmarks/pair-testing/24-graphs-scores.csv) |
| [25 · Unified-256-Adaptive](benchmarks/unified-256-adaptive/) | [How did rule-based selection compare with learned selection?](benchmarks/unified-256-adaptive/scores.csv) |
| [27 · Fresh benchmark pilot](benchmarks/note-27/) | [Where does rewriting repay its cost?](benchmarks/note-27/results.csv) |
| [28 · Which mathematical findings help Adaptive?](papers/LockLab-28.md) | [Which features changed coverage, search effort or elapsed time?](benchmarks/structure-recognition/LockLab-28.zip) |
| [30 · Recognizing equivalent dials](papers/LockLab-30.pdf) | [When does an equality rewrite help, and what does the proof audit establish?](benchmarks/structure-recognition/LockLab-30.zip) |

### C. Bounds and proof complexity

| Paper | Question and supporting work |
| --- | --- |
| [09 · Safe-turn bounds](papers/Safe-Turn-Bounds.pdf) | [How many readings are necessary in the worst case?](experiments/safe-turns/) |
| [10 · Compact repairs](papers/Compact-Repairs.pdf) | [Can finding a short repair encode the original problem?](experiments/compact-repairs/) |
| [12 · How deep is a safe turn?](papers/Safe-Turn-Depth.pdf) | [How far must split-and-propagate proofs go?](experiments/depth/) |
| [14 · Logarithmic choices](papers/LockLab-Logarithmic-Choices.pdf) | [Can rank bound the decisions needed to reduce a formula to 2-SAT?](experiments/choices/) |
| [17 · A key before a safe turn](papers/LockLab-Safe-Moves.pdf) | [Can global recovery cost less than certifying a local change?](experiments/safe-moves/) |
| [26 · Internal proof audit](papers/LockLab-26.pdf) | [Scripts, proof snapshots and reviewer checklist](papers/LockLab-26.zip) |

[Proofs and downloads for Notes 20–22](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md#full-study-packages-and-proofs) · [Research synopsis](SYNOPSIS.md)

### What the new results establish

Note 26 checked 12 arithmetic implications and 18,944 formula–substitution pairs. The proposed exponential cost of certifying a small move applies under specific expansion, girth and resolution assumptions. A unique solution alone is insufficient. The binary copies in Note 29 violate those assumptions, so the benchmark cannot validate the separation.

<a name="roadmap"></a>

### Research roadmap

1. **Solver.** Test whether a cheap check for matching clause pairs predicts when to rewrite. Compare against always and never rewriting on unseen families, charging for the check itself.
2. **Replication.** Repeat Note 27 independently on harder sparse contradictions and graph coloring. Report each family separately.
3. **Proof.** Seek outside review of Notes 17–19, especially the probability arguments. Proposed Note 31 would catalogue counterexamples by assumption.

<a name="how-unified-works"></a>

## 5. How LockLab’s frontier solver works

[Unified-256](benchmarks/unified-256/) uses four 64-bit words for up to 256 dials. It extracts parity equations, applies Gaussian elimination and propagates forced values. It ranks trial moves by literal signs and keeps a move when a repair proves that some solution survives if one exists. Otherwise it searches both branches.

Adaptive tests pairs at the root when no extracted equations remain and there are at most 2.5 clauses per used variable. The [optional rewrite](benchmarks/unified-256-rewrite/) runs first, then expands a returned key and checks every original clause.

<a name="reproduce-the-work"></a>

## 6. Code to reproduce the work

Use Python 3.12 on Linux or WSL. Running Unified-256 also requires a C++17 compiler with unsigned 128-bit support.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python -B benchmarks/pair-testing/check.py
python -B benchmarks/unified-256-adaptive/check.py
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/cross256.cnf --trace
python -B benchmarks/unified-256/certify.py
```

For Note 26, extract the [audit package](papers/LockLab-26.zip) and follow its README. To verify Note 27 from the repository root, run

```sh
(cd benchmarks/note-27 && python -B check.py)
```

[Fresh benchmark instructions](benchmarks/note-27/) · [Notes 28–30](benchmarks/structure-recognition/) · [Running guide](RUNNING.md)

<a name="research-references"></a>

## 7. Research references

- [UBC SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) supplies UF/UUF, AIM, Flat, DUBOIS, PRET and PHOLE. See [the dataset guide](benchmarks/pair-testing/) for sample sizes, encodings and exclusions.
- [Brendan McKay’s graph collection](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) supplies the connected nine-vertex graphs in Note 24.
- Xu, Hutter, Hoos and Leyton-Brown, [SATzilla — Portfolio-based Algorithm Selection for SAT](https://new.aaai.org/Library/JAIR/Vol32/jair32-014.php).

<details>
<summary>Full bibliography by topic, from safe moves to proof complexity</summary>

### Safe choices and repairs

The first five entries follow the bibliography in [Note 06](papers/Branch-Repair.pdf#page=6). A useful starting point is the distinction between **what must hold** in every solution and **what can safely be imposed** while preserving a solution.

1. Gwynne and Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529) (2013 preprint revision). Definition 4.3 gives the hierarchy behind unit propagation and failed-literal elimination, the two levels tested here.
2. Buss and Thapen, [DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400) (2021). Definitions 1.12 and 1.13 formalize how a witness can justify adding a constraint without changing whether a solution exists.
3. Heule, Kiesl and Biere, [Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf) (2019). Explains how to search for evidence that a branch can be discarded and how to check a residual clause by assuming its negation.
4. Anders, Codel and Heule, [Simplify, Order, Break, Repeat](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4) (2026). Section 2.1 interprets a substitution as a repair for assignments violating a new constraint. Our level-2 test allows stronger contradiction checks than ordinary unit propagation.
5. Bonacina, Bonet, Kolokolova and Lauria, [Conditional Autarkies: Hard Formulas Made Easy](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8) (2026). Section 2.1 distinguishes ordinary and conditional autarkies. The direct-satisfaction comparison in Note 06 uses ordinary autarkies.
6. Bordeaux, Cadoli and Mancini, [A Unifying Framework for Structural Properties of CSPs: Definitions, Complexity, Tractability](https://www.microsoft.com/en-us/research/publication/a-unifying-framework-for-structural-properties-of-csps-definitions-complexity-tractability/) (2008). The definition of *fixability* explains the single-dial case where all other bits can stay unchanged.
7. Kullmann and Marques-Silva, [Computing maximal autarkies with few and simple oracle queries](https://arxiv.org/abs/1505.02371) (2015). Background for the partial assignments that satisfy every clause they touch in Notes 04 and 07.
8. Heule, Kiesl and Biere, [Short Proofs Without New Variables](https://www.cs.cmu.edu/~mheule/publications/spr.pdf). How a witness can justify an extra constraint while preserving satisfiability. Note 08 tests a particular family of conditional changes.

### Compact repairs and one-dial proofs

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
- Allender, Chen, Lou, Papakonstantinou and Tang, [Width-Parameterized SAT: Time-Space Tradeoffs](https://theoryofcomputing.org/articles/v010a012/v010a012.pdf) (2014). How decomposing a graph can help a SAT solver. The related [separator argument](experiments/depth/proofs.md#6-a-sufficient-condition-for-finding-shallow-proofs) bounds the depth for a restricted class of locks.

### Complexity, search and decision

- Har-Peled, [NP Completeness I, Theorem 1.3.2](https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf). The 3-SAT result used in the [specified-turn reduction](experiments/safe-turns/supplement.md).
- Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/). The formal problem statement and the role of NP-completeness.
- Trevisan, [Computational Complexity, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14), and Aspnes, [Notes on Computational Complexity Theory, §5.3.1](https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf#page=52). How to reduce SAT to 3-SAT and recover a key from a decision procedure.
- Impagliazzo and Paturi, [On the Complexity of k-SAT](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/ImpagliazzoPaturi_2001_jcss.pdf) (2001), and [ETH for problems beyond 3-SAT](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf). The Exponential Time Hypothesis and what a faster exponential algorithm would establish.

### Rank, repeated work and proof limits

The mathematical appendices for [Note 14](experiments/choices/PROOFS.md), [Note 15](experiments/repetition/PROOFS.md), [Note 16](experiments/interfaces/PROOFS.md) and [Note 17](experiments/safe-moves/PROOFS.md) give the assumptions, arguments and full study bibliographies.

- Nishimura, Ragde and Szeider, [Detecting Backdoor Sets with Respect to Horn and Binary Clauses](https://ac.tuwien.ac.at/files/pub/nishimura-ragde-szeider-2004.pdf), and Meesum et al., [Rank Vertex Cover as a Natural Problem for Algebraic Compression](https://arxiv.org/abs/1705.02822). Related measures for reducing a search to a tractable residual problem.
- Van Bremen et al., [Symmetric Component Caching for Model Counting on Combinatorial Instances](https://www.cs.toronto.edu/~meel/Papers/aaai21-bdsrm.pdf). Matching equivalent subproblems before reusing results.
- Szeider, [Homomorphisms of Conjunctive Normal Forms](https://ac.tuwien.ac.at/files/pub/szeider-2003.pdf), and Gogate and Dechter, [A Complete Anytime Algorithm for Treewidth](https://arxiv.org/abs/1207.4109). Clause maps and bounds on elimination width.
- Eén and Biere, [Effective Preprocessing in SAT Through Variable and Clause Elimination](https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf), and [CadiBack](https://drops.dagstuhl.de/storage/00lipics/lipics-vol271-sat2023/LIPIcs.SAT.2023.3/LIPIcs.SAT.2023.3.pdf). Variable elimination and identifying bits fixed in every model.
- Pudlák, Scheder and Talebanfard, [Tighter Hard Instances for PPSZ](https://drops.dagstuhl.de/storage/00lipics/lipics-vol080-icalp2017/LIPIcs.ICALP.2017.85/LIPIcs.ICALP.2017.85.pdf), and Heule, Kiesl and Biere, [Strong Extension-Free Proof Systems](https://pubmed.ncbi.nlm.nih.gov/32226181/). Related examples of limited reasoning and other ways to certify reductions.

### Exception patterns and signed branching

The [Note 18 derivations](experiments/exception-choices/THEORY.md) address the cost of describing and recovering keys. [Note 19](experiments/overlapping/THEORY.md) studies what a solver loses when it sees only the parity summary.

- Sayir, [Binary Linear Codes over the Erasure Channel](https://kc-sigproc-dev.eng.cam.ac.uk/wp-content/uploads/sites/14/2025/03/cod1.pdf), pp. 7–8. A known set of erased positions makes linear decoding possible.
- Moore and Robson, [Hard Tiling Problems with Simple Tiles](https://arxiv.org/abs/math/0003039) (2001). The monotone one-in-three problem used in the fixed-pattern reduction.
- Heule and van Maaren, [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05-lah.pdf), second edition of the Handbook of Satisfiability (2021), Chapter 5. Complementary literal weights inform the signed branching experiment.
- Feldman, Perkins and Vempala, [On the Complexity of Random Satisfiability Problems with Planted Solutions](https://arxiv.org/abs/1311.4821) (2018 revision). Background for the planted distribution. Note 19 studies a restricted observation model and accepts any valid key.

### Hidden groups, NAE rules and screening

The full bibliographies are in the appendices for [Note 20](experiments/concealed/THEORY.md#references), [Note 21](experiments/reductions/THEORY.md#sources-and-prior-work) and [Note 22](experiments/screening/THEORY.md#sources).

- Darmann and Döcker, [On a simple hard variant of Not-All-Equal 3-Sat](https://doi.org/10.1016/j.tcs.2020.02.010), [Theorem 2 in the preprint](https://arxiv.org/abs/1908.04198). The restricted NP-complete problem used to test what can remain after grouping.
- Lagniez, Lonca and Marquis, [Improving Model Counting by Leveraging Definability](https://ijcai.org/proceedings/2016/112). Recovering variables from a smaller set of coordinates.
- Stanley, [Enumerative Combinatorics, volume 1](https://www.ms.uky.edu/~sohum/putnam/enu_comb_stanley.pdf), §4.7. Counting walks with transfer matrices.
- Gaspers and Szeider, [Backdoors to Satisfaction](https://arxiv.org/abs/1110.6387), and Dreier, Ordyniak and Szeider, [SAT backdoors — Depth beats size](https://doi.org/10.1016/j.jcss.2024.103520). How fixing a set of variables can expose a tractable problem.
- Radicchi et al., [Defining and identifying communities in networks](https://arxiv.org/abs/cond-mat/0309488). Counting triangles around edges, the idea behind the support score.
- Aspvall, Plass and Tarjan, [A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://doi.org/10.1016/0020-0190(79)90002-4). The implication graph used for 2-SAT.
- Kane and Watanabe, [A short implicant of CNFs with relatively many satisfying assignments](https://eccc.weizmann.ac.il/report/2013/176/). Partial assignments that guarantee a formula holds.
- Selman, Kautz and Cohen, [Noise strategies for improving local search](https://cdn.aaai.org/AAAI/1994/AAAI94-051.pdf). Background for the random-walk comparison.

</details>

<a name="historical-letters"></a>

## 8. Historical letters of interest

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
