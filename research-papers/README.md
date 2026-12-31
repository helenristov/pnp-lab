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

**Helena Ristov** · Working paper pending independent review · 27 December 2026 · 24 pages

The revised paper adds Studies 30–42, including 40A and 40B. It proves termination under explicit search contracts and separates checked answers from production execution correctness. The [final audit](09/studies/S42/LockLab-09-Study-42.pdf) classifies all 20 original obligations. Universal production correctness remains open.

**[Read the PDF](09/LockLab-09-Production-Correctness.pdf)** · [LaTeX](09/LockLab-09-Production-Correctness.tex) · [Study reports and verification packages](09/LockLab-09-Source-Index.md) · [Regression and performance data](../solvers/scc/tests/snapshots/README.md)

## 10 · [Sharp Gaps in the Model-Count Spectrum of Connected 3-CNF Formulas](10/)

**Helena Ristov** · Working paper pending independent review · 27 December 2026 · 12 pages

A connected strict 3-CNF formula on nine variables can have 341 or 352 satisfying assignments, but no count in between. The paper proves a sharp gap for every $n \ge 8$ and classifies all formulas attaining the lower endpoint.

**[Read the PDF](10/LockLab-10-Sharp-Gaps.pdf)** · [LaTeX](10/LockLab-10-Sharp-Gaps.tex) · [Verification files](10/checks/) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/10/LockLab-10-Source-and-Verification.zip)

## 11 · [Checkable certificates for a repair-based SAT engine](11/)

**Helena Ristov** · Working paper pending independent review · 28 December 2026 · 5 pages

Can a "no solution" answer from LockLab be checked by tools outside LockLab? A proof-logging build of the existing Native engine writes every UNSAT answer as a standard DPR proof, with each repair as one propagation-redundant line. No new solver is involved; the paper lists the four engine features the logging build switches off. Two independent checkers verified proofs for all 1,025 benchmark UNSAT cases, and 1,008 of them are shorter than the stored Glucose proofs.

**[Read the PDF](11/LockLab-11-Checkable-Certificates.pdf)** · [Results and supporting notes](11/) · [LaTeX](11/LockLab-11-Checkable-Certificates.tex) · [Scripts and data](../research-notes/repair-proofs/)

## 12 · [Toward lower bounds for propagation redundancy without new variables](12/)

**Helena Ristov** · Working paper pending independent review · 28 December 2026 · 12 pages

Exponential size for narrow PR refutations of random parity systems. Paper 12 takes up the question of superpolynomial lower bounds for PR without new variables (PR⁻). The paper extends a recent SPR⁻ lower bound to PR steps: on random 4-regular 3-XOR systems, every refutation that keeps the input clauses and whose non-RUP PR clauses have width at most (ln *n*)/25 − 2 needs 2<sup>Ω(*n*)</sup> lines. The bound is asymptotic and does not cover wider clauses.

**[Read the PDF](12/LockLab-12-Toward-PR-Lower-Bounds.pdf)** · [Results and supporting notes](12/) · [LaTeX](12/LockLab-12-Toward-PR-Lower-Bounds.tex) · [Proof notes and checks](../research-notes/repair-proofs/)

## 13 · [Linear localization for propagation redundancy without new variables](13/)

**Helena Ristov** · Working paper pending independent review · 30 December 2026 · 11 pages

Paper 13 proposes extending Paper 12’s exponential lower bound to all sublinear widths $w(n)=o(n)$ for non-RUP additions on random 4-regular 3-XOR systems. The proof retains every input clause and introduces no new variables. The accompanying audit examines each lemma and documents the scope of the finite checks.

**[Read the PDF](13/LockLab-13.pdf)** · [Adversarial audit](13/LockLab-13-Audit.pdf) · [LaTeX](13/LockLab-13.tex) · [Full verification package](13/LockLab-13-Source-and-Checks.zip)

## 14 · [Robust exponential lower bounds for propagation redundancy with exceptional wide inferences](14/)

**Helena Ristov** · Working paper pending independent review · 30 December 2026 · 17 pages

Paper 14 proposes that Paper 13’s exponential lower bound survives any fixed number of arbitrary-width non-RUP additions. Corollary 12 also covers a growing exception budget $k$ when $5^k(w+k+2)=o(n)$, where $w$ is the ordinary width limit. Both results retain the original input clauses and allow no new variables.

**[Read the PDF](14/LockLab-14.pdf)** · [Adversarial audit](14/LockLab-14-Audit.pdf) · [LaTeX](14/LockLab-14.tex) · [Full verification package](14/LockLab-14-Source-and-Checks.zip)

## 15 · [Exponential lower bounds for propagation redundancy without new variables on random 3-XOR](15/)

**Helena Ristov** · **Working paper pending independent review** · 30 December 2026 · 19 pages

Paper 15 proposes an exponential lower bound for unrestricted PR⁻ on random simple 4-regular 3-XOR systems, with probability tending to one. Theorem 1 removes all limits on width, witness size and the number of wide additions. Theorem 2 gives a stronger exponent for a subexponential number of distinct non-RUP clauses above a sublinear width cutoff. Both results allow deletion of derived clauses while retaining every input clause and using only the original variables.

**[Read the PDF](15/LockLab-15.pdf)** · [Adversarial audit](15/LockLab-15-Audit.pdf) · [LaTeX](15/LockLab-15.tex) · [Full verification package](15/LockLab-15-Source-and-Checks.zip) · [Run the checks](15/#replay)

## Additional research and verification

- [Research Note 47 · One easy family with three restricted costs](../research-notes/LockLab-Note-47.pdf) — conditional on Paper 04; combines the restricted representation, resolution and specified search-tree costs on an immediately satisfiable family.
- [R30 independent verification](../research-supplements/r30/) — contributed benchmark replay on a pinned historical solver revision.
- [Historical research supplements](../research-supplements/) — archival reports, source and checks for earlier investigations and interactive HTMLs.

All manuscripts and additional findings are working research pending independent review.
