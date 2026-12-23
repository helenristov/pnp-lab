# LockLab research papers

[LockLab](../README.md) · [Research notes](../research-notes/README.md) · [Evidence and open claims](../research-notes/REVIEW.md)

## 01 · [Residual rank thresholds for disjoint at-most-one constraints](01/)

**Helena Ristov** · Working paper · 18 December 2026 · 11 pages

How much of a Boolean assignment must a representation retain as queries fix more bits? For ten disjoint blocks, the paper gives exact rank thresholds for every even block size of at least 102, with one query budget left open. In the 1,024-variable example, allowing one more fixed bit raises the minimum rank from 503 to 505.

**[Read the PDF](01/LockLab-Residual-Rank-Thresholds.pdf)** · [Results and supporting notes](01/) · [LaTeX](01/LockLab-Residual-Rank-Thresholds.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/01/LockLab-Residual-Rank-Thresholds-Source.zip)

## 02 · [Projective 3-SAT: Unique-extension reductions and lower bounds on representation cost](02/)

**Helena Ristov** · Working paper · 18 December 2026 · 25 pages

Can a geometric pattern fixed for each input size encode a 3-CNF formula through literal signs alone? The paper gives a construction in which every solution extends uniquely. For its specified reference signing and direct readout, a computer-assisted lower bound rules out one edit per clause plus a fixed allowance in the worst case.

**[Read the PDF](02/LockLab-Projective-3SAT.pdf)** · [Results and supporting notes](02/) · [LaTeX](02/LockLab-Projective-3SAT.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/02/LockLab-Projective-3SAT-Source.zip)

## 03 · [LockLab Unified and Native: Construction and mathematical foundations of a SAT solver family](03/)

**Helena Ristov** · Working paper · 18 December 2026 · 17 pages

How does a solver decide when it can safely keep just one branch? The paper traces Unified through Unified-256 and Adaptive to Native and Native+. It explains the shared algebra, clause propagation and model repairs, then checks four implementations against exhaustive truth tables.

**[Read the PDF](03/LockLab-Unified-and-Native.pdf)** · [Results and supporting notes](03/) · [LaTeX](03/LockLab-Unified-and-Native.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/03/LockLab-Unified-and-Native-Source.zip)

## 04 · [Easy model recovery and hard first substitutions in 3-CNF](04/)

**Helena Ristov** · Working paper · 18 December 2026 · 15 pages

Can finding the unique solution be easier than proving a first simplification is valid? The paper gives a family where linear algebra recovers the solution, yet every new clause from a valid first substitution in the stated range requires an exponentially long resolution proof.

**[Read the PDF](04/LockLab-First-Substitutions.pdf)** · [Results and supporting notes](04/) · [LaTeX](04/LockLab-First-Substitutions.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/04/LockLab-First-Substitutions-Source.zip)

## 05 · [Model Counts and Affine Compression in Connected 3-CNF](05/)

**Helena Ristov** · Working paper · 18 December 2026 · 17 pages

Why can a formula be easy to satisfy yet expensive to represent exactly? On nine variables, a connected strict 3-CNF can have 341 or 352 solutions and no count in between. The paper proves a general gap, gives exact affine dimensions, and explains which question about preserving satisfiability alone is equivalent to P = NP.

**[Read the PDF](05/LockLab-Model-Counts-and-Affine-Compression.pdf)** · [Results and supporting notes](05/) · [LaTeX](05/LockLab-Model-Counts-and-Affine-Compression.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/05/LockLab-Model-Counts-and-Affine-Compression-Source.zip)

## 06 · [Model repairs and 2-SAT without branching](06/)

**Helena Ristov** · Working paper · 19 December 2026 · 29 pages

[Unified-SCC and Native-SCC](../solvers/scc/) solve all 2-SAT inputs before branching. They now certify exact binary representations of selected 3-SAT inputs. Both methods, the limits of detection and the integrated tests appear in Sections 20–24. On 408 three-literal clauses, each solver went from 131,071 main calls to zero. Section 25 retains the first Python comparison. Sections 26–28 cover the optional C++ checker, its agreement with Python and the [three-way timing results](../solvers/scc/tests/backends/summary.csv).

**[Read the PDF](06/LockLab-Repair-Verification.pdf)** · [Results and supporting notes](06/) · [LaTeX](06/LockLab-Repair-Verification.tex) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification-Source.zip)

## 07 · [Formal verification of Unified-SCC and Native-SCC](07/)

**Helena Ristov** · Working paper pending independent review · 20 December 2026 · 22 pages

What happens when binary certification fails? The paper proves correctness and termination for the specified procedures. A separate [Coq proof](07/LockLab07Execution/Bridge.v) shows that a modeled fallback returning UNSAT excludes every solution of the original formula. All [9,438 solver decisions](07/checks/combined.json) agreed with the reference checks. The [Section 20 follow-up](07/follow-up/) checks 274 earlier negative returns and refines the watch-list model. Establishing that every actual Python and C++ execution returning UNSAT after a decline fits the model remains open.

**[Read the PDF](07/LockLab-07-Formal-Verification.pdf)** · [Results and supporting notes](07/) · [LaTeX](07/LockLab-07-Formal-Verification.tex) · [Full verification package (ZIP)](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/07/LockLab-07-Review-Package.zip)

## 08 · [When model repair reduces search](08/)

**Helena Ristov** · Working paper pending independent review · 20 December 2026 · 10 pages

How much work does a safe repair save? [Study I](08/study-1/) isolates the effect of pure literals. In [Study II](08/study-2/), every variable occurs with both signs. On a 126-variable UNSAT input, each solver visits 131,075 main nodes with repair disabled or limited to pure targets. The first proof-backed repair leaves three nodes and the second leaves one. The proof concerns a constructed family with a fixed core and a redundant clause.

**[Read the PDF](08/LockLab-08-Model-Repair-and-Search.pdf)** · [Results and supporting notes](08/) · [LaTeX](08/LockLab-08-Model-Repair-and-Search.tex) · [Full review package (ZIP)](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/08/LockLab-08-Review-Package.zip)

## 09 · [From mathematical correctness to production execution](09/)

**Helena Ristov** · Working paper pending independent review · 23 December 2026 · 18 pages

Consolidates 29 studies of Unified-SCC and Native-SCC, from input capture through compiled execution, branching, memory ownership, failure cleanup and return. It presents conditional machine-checked results and the remaining universal execution-correspondence problem. The published snapshot wrappers passed the reported finite regression panels; 355 paired timing trials quantify their cost. All 29 original reports and verification archives accompany the manuscript.

**[Read the PDF](09/LockLab-09-Production-Correctness.pdf)** · [LaTeX](09/LockLab-09-Production-Correctness.tex) · [All 29 studies and verification packages](09/LockLab-09-Source-Index.md) · [Regression and performance data](../solvers/scc/tests/snapshots/README.md)

## Additional research and verification

- [Research Note 47 · One easy family with three restricted costs](../research-notes/LockLab-Note-47.pdf) — conditional on Paper 04; combines the restricted representation, resolution and specified search-tree costs on an immediately satisfiable family.
- [R30 independent verification](../research-supplements/r30/) — contributed benchmark replay on a pinned historical solver revision.
- [Historical research supplements](../research-supplements/) — archival reports, source and checks for earlier investigations and interactive HTMLs.

All manuscripts and additional findings are working research pending independent review.
