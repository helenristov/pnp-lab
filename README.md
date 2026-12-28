<a name="top"></a>

# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

I started LockLab with a simple question. If checking a combination is easy, why can finding one be so hard? That lock analogy grew into a family of Boolean satisfiability (SAT) solvers and 44 research notes.

<img src="docs/section.svg" width="4" height="15" alt=""> **Explore LockLab**<br>
[Interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Research & Findings](#research) · [Flagship solvers](#solver-guide) · [Run the solvers](#run) · [3-SAT families](#three-sat-families) · [Math procedures](#mathematical-procedures)

<a name="research"></a>
<a name="key-findings"></a>
<a name="3-breakthroughs-and-key-insights"></a>

<a name="research-achievements"></a> <a name="-research-achievements"></a>
<a name="research-papers"></a>
<a name="4-research-papers-by-focus-area"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> Research & Findings

**Latest papers** · [12 — PR lower bounds](research-papers/12/) · [11 — Checkable certificates](research-papers/11/) · [10 — Model counts](research-papers/10/)

*Working papers and research notes are pending independent review.*

<a name="other-accomplishments"></a> <a name="benchmark-results"></a> <a name="2-solver-benchmark-results"></a>
<a name="research-achievements-at-a-glance"></a>

<details>
<summary><strong>Research achievements at a glance</strong></summary>

| Achievement | Key result |
|---|---|
| [Narrow PR lower bound](research-papers/12/) | On random 4-regular 3-XOR, every refutation that keeps the input clauses and whose non-RUP PR clauses have width at most (ln *n*)/25 − 2 needs **2<sup>Ω(*n*)</sup> lines**. Asymptotic; pending independent review. |
| [Checked UNSAT proofs](research-papers/11/) | **All 1,025** benchmark UNSAT cases have DPR proofs from the engine's own reasoning, checked by two independent checkers; 1,008 are shorter than the stored Glucose proofs. |
| [Three restricted costs](research-notes/LockLab-Note-47.pdf) | Conditional on Paper 04: one immediately satisfiable family combines linear affine representation costs, exponential resolution proof length and exponential search under a specified tree policy. Pending independent review. |
| [Production-code verification](research-papers/09/) | Conditional search termination, scoped repair and independently replayable prototype refutations. The release recorded **786,432 binary decisions** in the snapshot release regression. Universal production correspondence remains open. |
| [Search with model repair](research-papers/08/) | On a constructed UNSAT family, both solvers visit exactly $4\cdot 2^k+3$ main nodes with repair off or limited to pure variables, for $k$ blocks. One proof-backed repair leaves **three**. The five-variable core stays fixed. [Recorded results](research-papers/08/study-2/results.csv) |
| [Fallback correctness](research-papers/07/) | In the verified model, whenever fallback search returns UNSAT, the original formula has no solution. Separately, **all 9,438 solver decisions** matched [reference checks](research-papers/07/checks/combined.json). |
| [Certified 3-SAT inputs](research-papers/06/) | **10,927 strict inputs per solver** solved without branching. Direct coverage certified 4,303 and logical implication certified 6,624. All 608 fallback controls reached the original engines. |
| [2-SAT coverage](research-papers/06/) | **2,691,127 → 0 main search calls** across 408 replays, including controls. Unified-SCC and Native-SCC verified each contradiction before branching. |
| [Solver performance](research-notes/LockLab-Note-36.pdf) | **41/48** dense random 3-SAT formulas solved by Native in the one-second benchmark. |
| [Search sensitivity](research-notes/LockLab-Note-39.pdf#page=8) | **0 to 65,535** main search splits on one formula as clause order changed. |
| [Structural compression](research-notes/LockLab-Note-39.pdf#page=9) | **262,144 candidates → 16 patterns** on the 64-variable example. |
| [Compression limits](research-notes/LockLab-Note-40.pdf#page=2) | **Exact minimum residual dimension** for preserving a positive solution count in one affine representation. |
| [Connection to P versus NP](research-notes/LockLab-Note-41.pdf#page=3) | Under the stated rules, a universal polynomial-time rewrite to logarithmic residual dimension exists **if and only if P = NP**. |

</details>

<a name="three-sat-families"></a>

<details>
<summary><strong>Recent 3-SAT families · Polynomial or exponential?</strong></summary>

**Which families scale well?** The SCC solvers have polynomial guarantees for certified binary reductions and specific repair families. In the scaling tests, Native-SCC’s time grew roughly linearly on three structured families. On random 3-SAT at ratio 4.26, its median search doubled about every 20 variables. These measurements describe the tested sizes only.

**How to read the results.** A decision counts an answer, a node counts a search state and a line counts a proof step. Fewer nodes can still take more time. The tables distinguish mathematical bounds, benchmark observations and proof checks. Working papers and experiments are pending independent review.

#### Where a mathematical bound applies

| 3-SAT family | Classification | Scope of the result |
|---|---|---|
| [Triples certified equivalent to 2-SAT](research-papers/06/) | **Polynomial decision time** | Both SCC solvers certified 10,927 strict inputs each. Direct coverage accounted for 4,303 and implication checks for 6,624. The guarantee covers accepted inputs. |
| [Unate triples and the fixed-core constructions](research-papers/08/) | **Polynomial work with repair** | Paper 08 gives an upper bound of $O(L^4)$ word operations for its first three theorems. Here $L$ includes input length and declared variables. With repair disabled, the negative pure-target construction has at least $2^k$ leaves for $k$ blocks. |
| [Mixed-sign blocks without pure literals](research-papers/08/study-2/results.csv) | **Exponential search without repair, polynomial work with repair** | On the negative family $S_k^-$, the specified policies visit $4 \cdot 2^k + 3$ main nodes with repair off or limited to pure targets. Full repair takes one main node and at most cubic work in the stated model. At 126 variables the counts were **131,075 → 3 → 1** for no repair, the first repair only and full repair. |
| [Random 4-regular 3-XOR encoded as triples](research-papers/12/) | **Exponential proof length under restrictions** | Paper 12 claims a high-probability asymptotic lower bound on simple instances. Proofs must retain all inputs, introduce no variables and limit non-RUP PR clauses to width $\lfloor (\ln n)/25 \rfloor - 2$. This bound concerns proof length. |

#### Frontier coverage by family

The [frontier pipeline](solvers/frontier/#the-frontier-pipeline) checks for known structure and returns `UNKNOWN` when it cannot certify a decision. Native-SCC and Unified-SCC can continue with general search within their engine limits. The full benchmark includes repository controls and longer clauses alongside 3-SAT.

| Family | Frontier decisions checked / tested | What the runs showed |
|---|---:|---|
| SATLIB uf50 and uuf50 | 0 / 2,000 | Both flagships answered all 2,000, split evenly between SAT and UNSAT. See the separate proof check below. |
| Cubic-graph parity | 80 / 80 | Parity reasoning settled 40 SAT and 40 UNSAT instances. |
| Parity with random triples | 0 / 80 | Both flagships returned 55 SAT and 25 UNSAT. The extra clauses obscured the parity structure. |
| Random triples, ratios 0.5 and 1.0 | 80 / 80 | The pipeline found partial assignments satisfying every clause they touched. |
| Random triples, ratios 2.0, 3.0 and 3.5 | 0 / 120 | Both flagships found solutions on all 120. |
| Random triples, ratios 4.26 and 5.0 | 0 / 80 | At 4.26 both reported 19 SAT and 21 UNSAT. At 5.0 both reported 40 UNSAT. |
| Hidden Horn | 40 / 40 | Renaming exposed Horn structure. Native-SCC returned 38 SAT and 2 UNSAT. |
| Random 3-XOR, densities 0.6 and 0.95 | 80 / 80 | Linear equations over GF(2) settled 50 SAT and 30 UNSAT cases. |
| Banded triples, windows 8 and 14 | 120 / 120 | Bounded elimination settled 34 SAT and 86 UNSAT cases. |
| Horn, XOR and banded components combined | 40 / 40 | Splitting exposed three recognizable components. Native-SCC answered all 40. Unified-SCC certified one and skipped 39. |
| Repository CNF files | 102 / 130 | Frontier decided six 1,076-variable inputs that both flagships skipped. |
| Pigeonhole with long clauses | 1 / 5 | Frontier decided 5 pigeons in 4 holes. Both flagships skipped all five. The 3-CNF encoding is tested separately below. |
| **Total** | **543 / 2,855** | **323 SAT, 220 UNSAT and 2,312 UNKNOWN.** The Paper 06 binary certification step alone decided 14. |

**Why the SATLIB totals differ.** Frontier returned `UNKNOWN` on all 2,000 SATLIB cases. The flagship solvers answered every one. In a separate experiment, [Paper 11’s Native logging build](research-notes/repair-proofs/crosscheck-summary.md) produced proofs for all 1,000 SATLIB UNSAT cases and 25 mixed UNSAT cases. Two checkers accepted them. These proofs establish the verdicts for those inputs. They do not certify the internal execution of the released solvers.

**All 1,092 previously unverified UNSAT records now have proof evidence.** Paper 11 covered 1,025 direct matches and one duplicate SATLIB example. The other 66 records represented 63 unique formulas. Glucose generated 63 new refutations and three checkers accepted all 63. [Original run](solvers/frontier/results/flagships.csv) · [Reconciliation and replay](solvers/frontier/consolidated/) · [Frontier data](solvers/frontier/results/runs.csv) · [Per-solver totals](#frontier-solvers)

#### How search scaled

Native-SCC medians over 20 seeded formulas at each of nine sizes, from 50 to 250 variables. Times are milliseconds per formula. [All sizes and fitted trends](solvers/frontier/#scaling-test) · [Recorded runs](solvers/frontier/results/scaling.csv)

| Family | Nodes, 50 → 250 variables | Time, 50 → 250 variables | Observed growth |
|---|---:|---:|---|
| Random 3-SAT, ratio 4.26 | 10.5 → 11,277 | 1.6 → 349.8 | Exponential fit for search, doubling every 19.8 variables |
| Hidden Horn | 13.5 → 102 | 1.5 → 10.4 | Near-linear time |
| 3-XOR, density 0.95 | 0 → 0 | 1.0 → 5.4 | Near-linear time, no branching |
| Banded, window 8 | 1 → 1 | 1.3 → 7.9 | Near-linear time, one main node |

Unified-SCC’s random median rose from 8 to 129 nodes over its tested range of 50–125 variables. [Kissat and Native-SCC](solvers/frontier/#kissat-on-the-same-random-formulas) agreed on all 100 shared random inputs. Native-SCC finished faster on 96. Kissat’s time included process startup and file input. Only Kissat was tested above 250 variables in this comparison.

#### Pigeonhole encoded as 3-SAT

**At 10 holes, the released Native engine visited 9,834,227 nodes. The experimental symmetry build visited 11.** Larger root repair budgets had no effect from five holes onward. Deeper repairs throughout search reduced node counts but did not consistently improve runtime.

| Test | Released engine | Experimental symmetry build |
|---|---:|---:|
| Unified, 8 holes | 140,087 nodes | 1 node |
| Native, 10 holes | 9,834,227 nodes | 11 nodes, 5.49 s total |
| Native, 11 holes | Timed out | 11 nodes, 7.92 s total |

At 11 holes, finding symmetries took 7.89 seconds. Both test builds matched brute force on all 3,004 small-case answers. The same approach saved no search nodes on the sampled random, hidden Horn, banded or XOR inputs. These are experimental builds. The measurements supply no general polynomial bound. [Variant results](solvers/frontier/results/pigeonhole-variants.csv) · [Symmetry controls](solvers/frontier/results/symmetry-random.csv) · [Test description](solvers/frontier/#a-symmetry-repair)

#### What the recent proof checks measured

| Test family | Observed result | Interpretation |
|---|---|---|
| [Paper 08 blocks, checked again in Paper 11](research-notes/repair-proofs/repo-families-summary.md) | Five UNSAT instances from 14 to 254 variables each took one main node and five added proof lines. | The replays support the repair result. The runtime argument comes from Paper 08. |
| [Tseitin on cubic graphs](research-notes/repair-proofs/xor-scale-tseitin-summary.md) | With Gaussian elimination disabled, the default logging build went from 8,191 median nodes at 36 variables to 131,071 at 48. | **Exponential pattern in the measured search.** A [separate cycle-flip prover](research-notes/repair-proofs/cycle-flip-summary.md) implements a **polynomial-size proof** construction. Both checkers accepted all 96 proofs. |
| [Random 3-XOR, two equations per variable](research-notes/repair-proofs/xor-scale-summary.md) | All 90 default runs through 48 variables produced verified refutations. Median search size was one node at every tested size. | **Empirical.** This sample differs from the random family in Paper 12. |
| [Parity benchmark](research-notes/repair-proofs/proofs-summary.md) | The logging build verified 20 of 40 within 120 seconds each. The other 20 timed out. | The released engine retains Gaussian elimination and decided all 40 without search. |
| [SATLIB and mixed proofs](research-papers/11/) | On 1,008 of 1,025 cases, the logging build added fewer lines than the stored Glucose proof. | 33,775 versus 67,600 added lines in total. Line counts alone do not measure verification time. |

#### Earlier comparisons and controls

| Family | Recorded outcome | Scope |
|---|---|---|
| [R30](research-supplements/r30/) | Both SCC solvers certified all four cases with both checker backends. Exhaustive counts were 256, 0, 256 and 256 in the published order. | Three SAT and one UNSAT on the pre-snapshot revision. |
| [Dense random 3-SAT](research-notes/LockLab-Note-36.pdf) | Native completed 41/48, simpler ranking 26/48, MiniSat 19/48 and Glucose 13/48. | One-second benchmark of the earlier engines. |
| [Hidden parity](research-notes/LockLab-Note-30.pdf) | Rewriting raised completions from 1,054 to 1,120 on one panel. On another 1,776 cases it added none and raised mean time 24.4% on common finishes. | The benefit depended on the input panel. |
| [OnePair and concealed encodings](research-notes/LockLab-Note-39.pdf) | Checking 16 patterns recovered 80 SAT and 80 UNSAT verdicts. Preprocessing avoided residual enumeration on 480 concealed encodings. | A smaller candidate set alone does not guarantee faster execution. |
| [Clause-order controls](research-notes/LockLab-Note-39.pdf#page=8) | One formula required between 0 and 65,535 splits across orderings. | A search-policy effect on the same logical input. |

</details>

<details>
<summary><strong>Papers 10–12 · Model counts, certificates and proof complexity</strong></summary>

**Working paper 12** · [Toward lower bounds for propagation redundancy without new variables (PDF)](research-papers/12/LockLab-12-Toward-PR-Lower-Bounds.pdf) · [Notes and verification](research-papers/12/) · [Proof notes and checks](research-notes/repair-proofs/) · *Pending independent review*

> **Progress on an open problem in proof complexity.** No superpolynomial lower bound is known for PR without new variables. On random 4-regular 3-XOR systems, the paper proves an exponential lower bound when every non-RUP PR clause is narrow, extending a recent SPR⁻ result to PR steps.

**Working paper 11** · [Checkable certificates for a repair-based SAT engine (PDF)](research-papers/11/LockLab-11-Checkable-Certificates.pdf) · [Notes and verification](research-papers/11/) · [Scripts and data](research-notes/repair-proofs/) · *Pending independent review*

> **Standard proofs for LockLab's answers.** A proof-logging build of the existing Native engine writes every UNSAT answer as a DPR proof, with each repair as one propagation-redundant step. Two independent checkers verified proofs for all 1,025 benchmark UNSAT cases.

**Working paper 10** · [Sharp Gaps in the Model-Count Spectrum of Connected 3-CNF Formulas (PDF)](research-papers/10/LockLab-10-Sharp-Gaps.pdf) · [LaTeX](research-papers/10/LockLab-10-Sharp-Gaps.tex) · [Verification package](research-papers/10/) · *Pending independent review*

> **Which solution counts are possible?** A connected strict 3-CNF formula on nine variables can have 341 or 352 satisfying assignments, but no count in between. The paper proves a sharp gap for every $n \ge 8$ and classifies all formulas attaining the lower endpoint.

</details>

<details>
<summary><strong>Papers 01–09 · Foundations, solver design and verification</strong></summary>

**Working paper 01** · [Residual rank thresholds for disjoint at-most-one constraints (PDF)](research-papers/01/LockLab-Residual-Rank-Thresholds.pdf) · [Notes and verification](research-papers/01/)

**Working paper 02** · [Projective 3-SAT and the cost of preserving every solution (PDF)](research-papers/02/LockLab-Projective-3SAT.pdf) · [Notes and verification](research-papers/02/)

**Working paper 03** · [How LockLab Unified and Native were built (PDF)](research-papers/03/LockLab-Unified-and-Native.pdf) · [Notes and verification](research-papers/03/)

**Working paper 04** · [Easy model recovery and hard first substitutions in 3-CNF (PDF)](research-papers/04/LockLab-First-Substitutions.pdf) · [Notes and verification](research-papers/04/) · [Related Note 47](#research-notes)

**Working paper 05** · [Model counts, affine compression and P versus NP (PDF)](research-papers/05/LockLab-Model-Counts-and-Affine-Compression.pdf) · [Notes and verification](research-papers/05/)

**Working paper 06** · [Model repairs and 2-SAT without branching (PDF)](research-papers/06/LockLab-Repair-Verification.pdf) · [Notes and verification](research-papers/06/)

**Working paper 07** · [Formal verification of Unified-SCC and Native-SCC (PDF)](research-papers/07/LockLab-07-Formal-Verification.pdf) · [Notes and verification](research-papers/07/) · *Pending independent review*

**Working paper 08** · [When model repair reduces search (PDF)](research-papers/08/LockLab-08-Model-Repair-and-Search.pdf) · [Notes and verification](research-papers/08/) · *Pending independent review*

**Working paper 09** · [From mathematical correctness to production execution (PDF)](research-papers/09/LockLab-09-Production-Correctness.pdf) · [Study reports and verification packages](research-papers/09/LockLab-09-Source-Index.md) · [Regression and performance](solvers/scc/tests/snapshots/README.md) · *Pending independent review*

> **27 December revision** · [Study 30](research-papers/09/studies/S30/LockLab-09-Study-30.pdf) covers search progress and stopping rules. The [final audit](research-papers/09/studies/S42/LockLab-09-Study-42.pdf) finds conditional support for 15 of 20 broad obligations. Four remain open and one lies outside the trusted runtime boundary. [Study 41](research-papers/09/studies/S41/LockLab-09-Study-41.pdf) shows why a terminating search can still exhaust a certificate budget. The experimental checks in [40A](research-papers/09/studies/S40A/LockLab-09-Study-40A.pdf) and [40B](research-papers/09/studies/S40B/LockLab-09-Study-40B.pdf) are distributed as research archives. The released solvers are unchanged.

</details>

<a name="research-notes"></a>

<details>
<summary><strong>Research notes · Complete index and featured Note 47</strong></summary>

[Browse all research notes](research-notes/README.md)

**Research Note 47** · [One easy family with three restricted costs (PDF)](research-notes/LockLab-Note-47.pdf) · [LaTeX](research-notes/LockLab-Note-47.tex) · [Source and original edition](research-notes/LockLab-Note-47-Source.zip) · *Pending independent review*. Conditional on Paper 04, a family with an immediate satisfying assignment has linear affine representation costs, an exponential resolution proof requirement for a forced literal and exponential search under one specified policy. No unrestricted SAT lower bound follows.

</details>

<a name="potentially-original-contributions"></a>

<details>
<summary><strong>Potentially original contributions</strong></summary>

The [originality shortlist](research-notes/LockLab-Originality-Shortlist.pdf) compares these ten claims with earlier work. Their originality remains unconfirmed.

<table>
<tbody>
<tr><th colspan="2" align="left" scope="rowgroup"><img src="docs/section.svg" width="4" height="15" alt=""> Mathematical limits of compression</th></tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-42.pdf"><img src="docs/note-42.svg" width="56" height="54" alt="Note 42"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-42.pdf">Exact residual-rank thresholds</a></strong> · <em>Working draft</em><br>
With at most 1,024 affine pieces in the example, fixing 102 bits instead of 101 raises the minimum worst-case rank from <strong>500 to 501</strong>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-43.pdf"><img src="docs/note-43.svg" width="56" height="54" alt="Note 43"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-43.pdf">Exact information requirements</a></strong> · <em>Working draft</em><br>
For large enough <i>n</i>, a satisfiable family matches the fixed-length storage cost of general 3-CNF for questions fixing up to three variables.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Affine-Lower-Bounds.pdf#page=5"><img src="docs/affine-review.svg" width="56" height="54" alt="Affine review"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Affine-Lower-Bounds.pdf">An abrupt compression threshold</a></strong> · <em>Working draft</em><br>
In the one-piece example, allowing questions about three variables instead of two raises the minimum rank from <strong>zero to the full dimension <i>n</i></strong>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-14.pdf"><img src="docs/notes-14-15.svg" width="56" height="54" alt="Notes 14–15"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-15.pdf">Separation between representation measures</a></strong> · <em>Restricted-family result</em><br>
On the same grids, one method’s required rank grows linearly with the number of variables. The other method’s largest required block stays at seven.</td>
</tr>
</tbody>
<tbody>
<tr><th colspan="2" align="left" scope="rowgroup"><img src="docs/section.svg" width="4" height="15" alt=""> Hidden structure and information loss</th></tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-03.pdf#page=6"><img src="docs/note-03.svg" width="56" height="54" alt="Note 03"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-03.pdf#page=6">Projective 3-SAT</a></strong> · <em>Proposed reduction</em><br>
Changing only literal signs on a fixed geometric pattern would encode general 3-SAT. Each solution on the variables used in the input would extend uniquely.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-20.pdf#page=3"><img src="docs/note-20.svg" width="56" height="54" alt="Note 20"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-20.pdf#page=3">Balanced sign transformations</a></strong> · <em>Constructed example</em><br>
Four formulas on 81 variables preserve every triple, each variable’s sign counts and each clause’s sign parity, yet have <strong>4, 2, 2 or 0 solutions</strong>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-19.pdf#page=6"><img src="docs/note-19.svg" width="56" height="54" alt="Note 19"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-19.pdf">Parity information loss</a></strong> · <em>Constructed family</em><br>
Exponentially many formulas have the same parity summary, yet each has a different unique solution.</td>
</tr>
</tbody>
<tbody>
<tr><th colspan="2" align="left" scope="rowgroup"><img src="docs/section.svg" width="4" height="15" alt=""> Repair and proof complexity</th></tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-08.pdf"><img src="docs/notes-08-09.svg" width="56" height="54" alt="Notes 08–09"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-09.pdf">Exact repair complexity</a></strong> · <em>Restricted-family result</em><br>
For a family of conditional XOR repairs, the notes give the exact worst-case and average numbers of bits a repair must read.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-10.pdf"><img src="docs/note-10.svg" width="56" height="54" alt="Note 10"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-10.pdf">Universal repair hardness</a></strong> · <em>Proposed theorem</em><br>
For each fixed positive change budget, the note claims coNP-completeness for deciding whether one target literal is reachable from every solution.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-17.pdf#page=9"><img src="docs/note-17.svg" width="56" height="54" alt="Note 17"></a></td>
<td valign="middle"><strong><a href="research-notes/LockLab-Note-17.pdf#page=9">Separation between discovery and proof complexity</a></strong> · <em>Preliminary proof</em><br>
Linear algebra recovers the unique solution in the proposed family. Certifying any permitted small first substitution would require an exponentially long resolution proof. See Notes <a href="research-notes/LockLab-Note-18.pdf">18</a>, <a href="research-notes/LockLab-Note-19.pdf">19</a> and the <a href="research-notes/LockLab-Note-26.pdf">Note 26 audit</a>.</td>
</tr>
</tbody>
</table>

</details>

<a name="open-research-questions"></a>

<details>
<summary><strong>Open research questions</strong></summary>

- **The 108-pin case.** Can rank 501 still answer every question that fixes up to 108 bits in the ten-block example? [Note 46](research-notes/LockLab-Note-46.pdf)
- **Solver correctness.** Does every actual Python and C++ execution that returns UNSAT after certification fails follow the verified model? [Paper 07, Section 20](research-papers/07/LockLab-07-Formal-Verification.pdf#page=20) · [Paper 09 final audit](research-papers/09/studies/S42/LockLab-09-Study-42.pdf) · [Verification follow-up](research-papers/07/follow-up/)
- **Independent verification.** Can independent reviewers confirm the proposed reductions and the assumptions behind the [resolution proof](research-notes/LockLab-Note-26.pdf)?
- **Representation and decision time.** When does a limit on what a representation can preserve also constrain the time needed to decide satisfiability? The current bounds apply to specific representations. P versus NP remains open.
- **PR without new variables.** Can the narrow-clause lower bound of [Paper 12](research-papers/12/) be extended to wider PR clauses, or to refutations that delete input clauses? A superpolynomial lower bound for PR⁻ remains open.
- **Replication.** Does Native’s advantage on the 48 dense formulas persist on independently selected benchmarks and different time limits?

</details>

<a name="solver-guide"></a>
<a name="flagship-solvers"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> Flagship solvers

LockLab's current flagship generation combines structural recognition, certified binary reduction, algebraic reasoning and model repair with general 3-SAT search when certification declines.

<a name="frontier-solvers"></a>

<details>
<summary><strong>Frontier solver findings · 2,855 formulas, 23 families and a symmetry experiment</strong></summary>

**Symmetry reduced Native’s search from 9,834,227 nodes to 11** on the 3-CNF encoding of 11 pigeons in 10 holes. Increasing the released solver’s repair budget alone left the node count unchanged. The experimental build recognized that pigeons are interchangeable. Finding those symmetries took 5.45 of its 5.49 seconds. The released solvers are unchanged. [Pigeonhole experiments](solvers/frontier/#do-model-repairs-help-on-pigeonhole) · [Variant data](solvers/frontier/results/pigeonhole-variants.csv)

**All 5,403 answers were correct and supported by checked evidence** across 2,842 of the 2,855 benchmark records. Both solvers answered 2,561 of those records and agreed on every one. Neither timed out or crashed. Skipped inputs are excluded from the accuracy totals.

| Solver | Checked SAT witnesses | Proof-backed UNSAT | Correct / answered | Skipped |
|---|---:|---:|---:|---:|
| Native-SCC | 1,534 | 1,308 | **2,842 / 2,842** | 13 |
| Unified-SCC | 1,402 | 1,159 | **2,561 / 2,561** | 294 |
| **Combined calls** | **2,936** | **2,467** | **5,403 / 5,403** | **307** |

The original comparison matched 216 Native-SCC and 67 Unified-SCC UNSAT answers to checked proofs. The [consolidated review](solvers/frontier/consolidated/) covered the remaining 1,092 shared records. Independent proofs establish the answers on these inputs, without certifying every step of the released engines.

The [separate frontier pipeline](solvers/frontier/#the-frontier-pipeline) recognizes structure and returns a checkable assignment or refutation. It decided **543 cases** (323 SAT and 220 UNSAT), including all 280 hidden Horn, 3-XOR, banded and mixture cases. It returned `UNKNOWN` on the remaining 2,312. For comparison, Paper 06’s binary certification step alone decided 14 cases before search.

**How did search scale?** With 20 formulas per size, Native-SCC’s median search on random 3-SAT at 4.26 clauses per variable rose from **10.5 nodes at 50 variables to 11,277 at 250**. The fitted trend doubled about every 20 variables. Median time grew roughly linearly on hidden Horn, 3-XOR and banded inputs over that range. These measurements establish no asymptotic bound.

Native-SCC finished faster than Kissat on **96 of 100** shared random formulas. All verdicts agreed. Kissat’s timings included process startup and file input, which mattered most on small cases.

*Experimental results pending independent review.* [Full report and reproduction steps](solvers/frontier/) · [Flagship data](solvers/frontier/results/flagships.csv) · [Frontier data](solvers/frontier/results/runs.csv) · [Scaling and Kissat comparison](solvers/frontier/#scaling-test)

</details>

<details>
<summary><strong>Compare Native-SCC and Unified-SCC</strong></summary>

| Solver | Role | 2-SAT | 3-SAT | Fallback engine limit |
|---|---|---|---|---:|
| **[Native-SCC](solvers/scc/native_scc.py)** | **Primary flagship** · Native C++ engine with optional equality rewriting | SCC | Certified SCC or Native search | 256 variables |
| **[Unified-SCC](solvers/scc/unified_scc.py)** | **Companion flagship** · Unified algebraic and repair engine | SCC | Certified SCC or Unified search | 128 variables |

**[Solver guide and examples](solvers/scc/) · [Run the solvers](#run) · [Mathematical proofs and verification](#flagship-guarantees) · [Performance comparisons](#solver-timings)**

</details>

<a name="mathematical-procedures"></a>

<details>
<summary><strong>Mathematical procedures · Checking answers and proving correctness</strong></summary>

**What would it take to verify every run?** For every supported input F, the solver must terminate, every SAT answer must supply a satisfying assignment and every UNSAT answer must exclude all assignments. LockLab proves parts of this statement under specific assumptions. The full connection to every Python and C++ execution remains open.

**1. Check the binary reduction.** Both SCC solvers keep the short clauses of F. When two triples differ only in the sign of their third literal, they imply a binary clause.

$$
(a \lor b \lor c) \land (a \lor b \lor \neg c) \equiv (a \lor b).
$$

Call the binary candidate B. Its construction gives F ⇒ B. To prove B ⇒ F, check that each triple contains a clause of B or that forcing its three literals false makes B inconsistent. If every triple passes at least one of these tests, F and B have exactly the same models. A failed certification leaves the original question undecided. [Paper 06](research-papers/06/)

**2. Check the implication graph.** For each binary clause a ∨ b, draw ¬a → b and ¬b → a. A unit a gives ¬a → a. An empty clause is an immediate contradiction. Otherwise, the binary formula is UNSAT exactly when some x and ¬x belong to the same strongly connected component. Paths in both directions certify that contradiction. When no such pair exists, a component ordering yields a model. [Solver guide](solvers/scc/#what-is-certified)

**3. Check fallback reasoning.** When the binary test declines, the general engines can use additional reasoning. Each operation has a separate proof obligation.

| Operation | What must hold |
|---|---|
| Unit propagation | Every forced literal holds in all models compatible with the current branch. |
| Gaussian elimination over GF(2) | The active parity equations must be justified in the current state. Row operations preserve their solutions. A candidate still has to satisfy the original clauses. |
| Model repair | Every solution discarded by a commitment must map to a retained solution that respects earlier commitments. Several discarded solutions may map to the same one. |
| Branching | Both values of an unassigned variable must be covered. A saved sibling must remain available until it is explored or soundly excluded. |

**4. Check a returned answer.** For SAT, evaluate every original clause on the returned assignment. For UNSAT, the separate [Paper 11 logging build](research-papers/11/) produces proofs that external checkers can replay. A reverse unit propagation (RUP) step leads to a contradiction when its clause is negated. A propagation redundancy (PR) step supplies a witness that justifies preserving satisfiability. The empty clause completes the refutation. This build disables Gaussian elimination and other operations.

**5. Check the scope of the proof.** [Paper 07](research-papers/07/) proves properties of a mathematical model. [Paper 09, Study 42](research-papers/09/studies/S42/LockLab-09-Study-42.pdf) identifies the remaining work on real execution, reachable transitions, final rejection and delivery of an answer. A checked certificate establishes one verdict. It cannot establish termination or a polynomial running time on every input.

</details>

<a name="flagship-guarantees"></a>

<details>
<summary><strong>Mathematical guarantees and verification</strong></summary>

| Result | What LockLab established |
|---|---|
| **Polynomial-time 2-SAT** | Both flagship solvers decide every valid 2-CNF input (SAT or UNSAT) through strongly connected components, without general search. [Paper 06](research-papers/06/) |
| **Polynomial-time certified 3-SAT** | Direct coverage and logical implication certify an equivalent binary formula that preserves **every satisfying assignment**. With $m$ clauses, $M=m+1$ and $u$ uncovered triples, the stated word-operation bounds are $O(M\log(2M))$ for direct coverage and $O(M\log(2M)+uM)$ for implication certification and decision; returning a complete key adds $O(n)$ work for $n$ variables. These bounds apply to the implemented candidate and certified families. [Paper 06](research-papers/06/) · [Technical guide](solvers/scc/#what-is-certified) |
| **Model repair and search reduction** | On a constructed UNSAT family with no pure literals, the proof-backed repair reduces main search from exponential to constant node count. At 126 variables, both solvers went from **131,075 → 3 → 1** main nodes. This is a family-specific result, not a general polynomial-time bound. [Paper 08](research-papers/08/) |
| **Machine-checked UNSAT soundness** | In the verified mathematical model, a finite admitted fallback rejection excludes every solution of the original formula. All **9,438** recorded solver decisions agreed with the reference checks. [Paper 07](research-papers/07/) |
| **Production-code verification** | [Paper 09](research-papers/09/) adds **Studies 30–42** on termination, independently checked answers and the limits of production verification. [Final audit](research-papers/09/studies/S42/LockLab-09-Study-42.pdf) · [Reports and verification packages](research-papers/09/LockLab-09-Source-Index.md) |

**Results in practice.** On the [69-variable certified example](solvers/scc/examples/chain16-strict.cnf), both flagships reduced **131,071 main search calls to zero** by certifying that 200 binary clauses preserve all solutions of the original 408 three-literal clauses.

**Verification of the current release.** The [snapshot regression record](solvers/scc/tests/snapshots/README.md) includes **786,432 binary decisions**, **672 deliberately mutated public solve calls** (336 actual fallbacks), and **355 paired timing trials**, with no mismatches reported in the named regression checks. Private clause capture isolates later mutations after a successful copy; it is not atomic during copying. The timings also document the overhead of the additional protection.

**Scope and open questions.** The fallback engines are limited to 100,000 clauses and the variable counts shown above. Pure 2-SAT and successfully certified inputs bypass those engine caps. When certification declines, the original search algorithms are used. Universal correspondence between actual production executions and the verified model, and a universal polynomial-time bound for arbitrary 3-SAT, remain open. The working papers are pending independent review.

**Optimized certification.** In the earlier [Paper 06 benchmark](#solver-timings), the optional C++ checker cut the time for 4,095 small direct cases from **513 to 22 ms** in Unified-SCC and **482 to 28 ms** in Native-SCC, compared with the Python checker. Both compiled versions beat their original engines in eight of ten groups. These measurements precede the snapshot update; see the [current release comparison](solvers/scc/tests/snapshots/README.md) for the additional overhead.

</details>

<a name="earlier-solvers--research-and-development-history"></a>

<details>
<summary><strong>Earlier solvers and development history</strong></summary>

The foundational algorithms and earlier implementations remain available for reproduction, benchmarking and research. They use general search for both 2-SAT and 3-SAT.

| Solver | Research lineage | 2-SAT | 3-SAT | Engine limit (variables) |
|---|---|---|---|---:|
| [Unified](benchmarks/unified/) | Foundational Unified solver | General search | Yes | 128 |
| [Unified-256](benchmarks/unified-256/) | Extended-capacity Unified | General search | Yes | 256 |
| [Unified-256-Adaptive](benchmarks/unified-256-adaptive/) | Adaptive repair and search | General search | Yes | 256 |
| [Native](solvers/fast.py) | Original Native engine | General search | Yes | 256 |
| [Native+](solvers/candidate.py) | Experimental Native probe-width variant | General search | Yes | 256 |

[Construction of Unified and Native (Paper 03)](research-papers/03/) · [Original solver sources](solvers/) · [Preserved pre-snapshot versions](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223) · [3-SAT checks](solvers/scc/tests/coverage/checks.txt) · [408 earlier 2-SAT replays](solvers/scc/tests/before-after.csv)

</details>

<a name="how-unified-works"></a>
<a name="5-how-the-unified-solver-works"></a>
<a name="reproduce-the-work"></a>
<a name="run"></a>
<a name="6-code-to-reproduce-the-work"></a>

## <img src="docs/section.svg" alt=""> Run the solvers

<details>
<summary><strong>Quick start · Run 2-SAT and certified 3-SAT without a build</strong></summary>

**2-SAT · No build required.** The first example returns a satisfying assignment. The second returns the two implication paths that prove the contradiction on 118 variables.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/forced.cnf
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/connected-w7-k16.cnf --json
```

**Certified 3-SAT · No build required.** Run the 408 triples through direct coverage, then try a five-clause input where one extra implication check is needed.

```sh
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --decision-only
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --json
```

</details>

<details>
<summary><strong>Optional C++ checker and fallback engines</strong></summary>

**Optional C++ checker.** Build once with CPython 3.12, development headers and `g++` on Linux. Both solvers automatically use the local build when available. Choose `--backend python` to force the reference checker or `--backend cpp` to require the extension. [Backend guide](solvers/scc/#optional-c-backend)

```sh
python3 -BS solvers/scc/build_backend.py
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --backend cpp --json
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --backend cpp --decision-only
```

**Original engines and fallback.** Use Linux or WSL, CPython 3.12 with development headers and a C++17 compiler. The last command checks archived results.

```sh
python3 -B solvers/solve.py --solver native solvers/examples/sat.cnf
python3 -B solvers/solve.py --solver native-plus solvers/examples/unsat.cnf
python3 -B research-notes/check.py
```

</details>

<details>
<summary><strong>Solver guides and reproduction instructions</strong></summary>

[Original solvers](solvers/) · [SCC solver guide](solvers/scc/) · [Reproduce Paper 06](research-papers/06/CHECKS.md) · [Reproduce Paper 07](research-papers/07/CHECKS.md) · [Reproduce Paper 08](research-papers/08/CHECKS.md) · [Paper 09 verification index](research-papers/09/LockLab-09-Source-Index.md) · [Reproduce Paper 10](research-papers/10/#reproduction) · [Run guide](RUNNING.md)

</details>

<a name="interactive-research"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> Interactive research

**[Open the interactive research hub](https://helenristov.github.io/pnp-lab/)** · Three browser-based explanations of Paper 09's verification investigation.

<details>
<summary><strong>Proof register, branch walkthrough and equation explorer</strong></summary>

| Interactive tool | Explore | |
|---|---|---|
| **[Proof register](https://helenristov.github.io/pnp-lab/proof-register.html)** | Search and filter proof obligations, evidence and outstanding gaps from the earlier 25-study audit. | [Open in browser](https://helenristov.github.io/pnp-lab/proof-register.html) |
| **[Branch walkthrough](https://helenristov.github.io/pnp-lab/branch-walkthrough.html)** | Step through the parent state, both probes, saved alternatives and recursive search. | [Open in browser](https://helenristov.github.io/pnp-lab/branch-walkthrough.html) |
| **[Equation lifecycle explorer](https://helenristov.github.io/pnp-lab/equation-branches.html)** | Explore model sets before and after repair, learned equations and a conflict. | [Open in browser](https://helenristov.github.io/pnp-lab/equation-branches.html) |

*Working findings pending independent review.* The visualizations illustrate selected models and execution evidence; universal production-code correspondence remains open. [Paper 09](research-papers/09/) · [Original HTML files for offline use](research-supplements/paper-09/).

</details>

<details>
<summary><strong>🔐 Before We Learned to Speak SAT — A Translation Guide</strong></summary>

<p>Forty-three research notes and a family of SAT solvers later, it seemed appropriate to learn the official vocabulary.</p>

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

<a name="mathematical-claims-and-experiments"></a>

## <img src="docs/section.svg" width="5" height="21" alt=""> Benchmarks and mathematical claims

<a name="solver-timings"></a>

<details>
<summary><strong>How fast are Unified-SCC and Native-SCC with C++?</strong></summary>

On 4,095 small direct cases, compiled Unified-SCC was **4.45×** as fast as Unified and compiled Native-SCC was **2.81×** as fast as Native. On 6,624 implication cases the ratios were **3.18×** and **3.10×**. The original engines finished sooner on the fallback and repair groups in this run.

Median milliseconds per pass across six trials, one for each ordering of the original engine, SCC with Python and SCC with C++. Lower is faster. Timings cover warmed calls on parsed inputs, including certification and any fallback. The first row uses Python for pure 2-SAT in both SCC modes.

| Group | Cases | Unified | SCC Python | SCC C++ | Native | SCC Python | SCC C++ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2-SAT · 118 variables · UNSAT | 1 | 468.48 | 1.34 | 1.40 | 365.29 | 0.745 | 0.765 |
| 3-SAT · 69 variables · UNSAT | 1 | 591.75 | 4.29 | 0.168 | 556.25 | 3.62 | 0.315 |
| 3-SAT · 69 variables · SAT | 1 | 1.17 | 3.26 | 0.162 | 0.636 | 4.65 | 0.113 |
| Small direct cases | 4,095 | 96.68 | 512.65 | 21.72 | 78.58 | 482.23 | 27.98 |
| Equality paths | 72 | 18.68 | 80.56 | 3.93 | 6.93 | 83.74 | 3.95 |
| Other equality groups | 134 | 804.95 | 279.09 | 11.14 | 805.98 | 276.04 | 9.01 |
| Implication only | 6,624 | 136.53 | 879.56 | 42.96 | 136.22 | 687.07 | 43.95 |
| Fallback controls | 608 | 8.64 | 55.25 | 8.97 | 11.13 | 62.56 | 12.59 |
| Mixed widths | 512 | 9.19 | 60.25 | 7.86 | 8.99 | 62.23 | 7.17 |
| Repair cases | 164 | 7.38 | 47.27 | 9.06 | 5.51 | 48.85 | 7.19 |

A separate 20-pass comparison found a median extra **4.12 µs** per call for Unified-SCC and **4.93 µs** for Native-SCC on the 608 fallback controls. The Native repair result changed direction in that follow-up. These selected groups do not estimate general 3-SAT performance.

[Paper 06, Section 27](research-papers/06/LockLab-Repair-Verification.pdf#page=27) · [Summary](solvers/scc/tests/backends/summary.csv) · [Trial data](solvers/scc/tests/backends/trials.csv) · [Paired runs](solvers/scc/tests/backends/paired.csv) · [Reproduce](research-papers/06/CHECKS.md#7-compare-the-python-and-c-backends)

</details>

<a name="1-weighted-variable-selection-helped-native-solve-15-more-formulas"></a> <a name="weighted-variable-selection-helped-native-solve-15-more-formulas"></a>

<details>
<summary><strong>How Native compared with MiniSat and Glucose</strong></summary>

<table><tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-36.pdf"><img src="docs/note-36.svg" width="56" height="54" alt="Note 36"></a></td>
<td valign="middle"><strong>Native solved 41 of 48 dense random 3-SAT formulas.</strong> On this benchmark, that was more than twice MiniSat’s total and more than three times Glucose’s.</td>
</tr></table>

| Solver | Solved | Completion rate |
|---|---:|---:|
| **LockLab Native** | **41/48** | **85.4%** |
| Native with simpler variable ranking | 26/48 | 54.2% |
| MiniSat 2.2 | 19/48 | 39.6% |
| Glucose 4.2 | 13/48 | 27.1% |

When we simplified only the rule for choosing the next variable, Native lost 15 completions. **Thirteen of those formulas were unsatisfiable.** Weighted ranking helped Native prove that no solution existed.

Each formula had 250 variables and 1,065 clauses. Each completion required three correct runs within one CPU second apiece. The first 24 cases guided the study. The next 24 used fresh seeds from the same generator. On [80 separate SATLIB cases](research-notes/LockLab-Note-35.pdf), Native, Native+, MiniSat and Glucose all finished and MiniSat had the lowest mean time. [Trial logs](research-notes/LockLab-Note-36.zip)

</details>

<a name="2-the-same-formula-took-zero-or-65535-search-splits"></a> <a name="the-same-formula-took-zero-or-65535-search-splits"></a>

<details>
<summary><strong>How clause order affected the repair budget</strong></summary>

<table><tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-39.pdf#page=8"><img src="docs/note-39.svg" width="56" height="54" alt="Note 39"></a></td>
<td valign="middle"><strong>Only the clause order changed.</strong> Native’s first repair attempt and its remaining budget predicted the exact split count on <strong>128 of 128</strong> additional shuffles of this one formula.</td>
</tr></table>

The 64 variables, 160 clauses and logical answer stayed fixed. The order changed how Native spent its limited repair budget before branching. Zero splits still involved computation.

In a [separate experiment](research-notes/LockLab-Note-36.pdf), changing the first two values Native tried cut median CPU time from **1,093 ms to 84 ms** on one instance, about a 13-fold speedup. MiniSat took 76 ms.

</details>

<a name="3-linear-algebra-reduced-262144-candidates-to-16-patterns"></a> <a name="linear-algebra-reduced-262144-candidates-to-16-patterns"></a>

<details>
<summary><strong>How the residual projection bound works</strong></summary>

<table><tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-39.pdf#page=9"><img src="docs/note-39.svg" width="56" height="54" alt="Note 39"></a></td>
<td valign="middle"><strong>A 16,384-fold reduction in candidates.</strong> On the 64-variable OnePair formula, the linear equations left 18 independent choices. The remaining clauses could distinguish only four independent bits.</td>
</tr></table>

Checking 16 patterns per formula recovered **all 80 SAT and 80 UNSAT verdicts** in the OnePair family. Preprocessing and structural analysis also eliminated residual enumeration on 480 concealed encodings drawn from 160 source formulas.

Candidate reduction and speed can diverge. On 240 random formulas, five preprocessing rounds reduced the median residual dimension from 150 to 133 while mean CPU time **rose 20.6%**.

<strong>Counting independent bits</strong>

For a consistent system <i>Ax</i> = <i>b</i> over the binary field, let the columns of <i>K</i> form a basis of the kernel of <i>A</i>. Let <i>P</i> select the variables appearing in the remaining clauses. The residual dimension <i>q</i> counts the independent bits visible to those clauses.

<!-- TeX: q=\operatorname{rank}(PK)=\operatorname{rank}\begin{pmatrix}A\\P\end{pmatrix}-\operatorname{rank}(A). -->
<p align="center"><img alt="q = rank(PK) = rank of the matrix formed by stacking A above P, minus rank(A)." src="docs/residual-projection.svg" width="378"></p>

For input length <i>N</i>, explicit enumeration takes at most

<!-- TeX: T(N)\leq\operatorname{poly}(N)\,2^q. -->
<p align="center"><img alt="T(N) ≤ poly(N) × 2 to the power q." src="docs/residual-runtime.svg" width="210"></p>

In this example 2<sup>18</sup> / 2<sup>4</sup> = 16,384 linear candidates share each pattern. In another [constructed example](research-notes/LockLab-Note-20.pdf), six independent choices described all 64 models of a 209,952-variable formula.

</details>

<a name="4-established-mathematical-limits-on-compression"></a> <a name="established-mathematical-limits-on-compression"></a> <a name="an-easy-formula-can-resist-compression"></a>

<details>
<summary><strong>Why preserving 72,097 solutions takes all 17 dimensions</strong></summary>

<table><tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-40.pdf#page=2"><img src="docs/note-40.svg" width="56" height="54" alt="Note 40"></a></td>
<td valign="middle"><strong>LockLab derived an exact arithmetic characterization of the minimum residual dimension</strong> of a single affine representation that preserves the number of satisfying assignments.</td>
</tr></table>

For a formula with $M>0$ satisfying assignments, the minimum depends only on $M$.

$$
\boxed{q_{\min}=\lceil\log_2 M\rceil-\nu_2(M)}
$$

Here $\nu_2(M)$ counts how many times $M$ can be divided evenly by two.

**Some formulas are easy to satisfy yet resist logarithmic compression.** In one [17-variable example](research-notes/LockLab-Note-40.pdf#page=3), setting a single variable to true satisfies every clause. Preserving the exact count of **72,097 solutions** requires all 17 dimensions.

This example belongs to an infinite family that rules out one proposed route to a universal polynomial-time SAT solver. In this framework, no rewrite can preserve the exact solution count for every formula and guarantee $q=O(\log N)$, where $N$ is the input length.

<strong>Why the solution count matters</strong>

Each accepted pattern represents the same number of solutions, and that number is a power of two. An odd total forces each pattern to represent exactly one solution. Sixteen bits distinguish only 65,536 patterns, too few for 72,097 solutions.

The example is the $k=8$ member of the family $F_k=\bigwedge_{i=1}^k(x\lor y_i\lor z_i)$ with distinct pairs. Setting $x$ to true gives $4^k$ solutions. Setting it to false gives $3^k$ more. For every $k\geq 1$, the sum $M=4^k+3^k$ is odd and exceeds half of all possible assignments. The minimum is therefore $q_{\min}=2k+1=n$, the full number of variables.

This bound applies to the representation. It gives no lower bound on the time required to decide SAT in general.

</details>

<a name="5-connected-representation-complexity-to-p-versus-np"></a> <a name="connected-representation-complexity-to-p-versus-np"></a> <a name="preserving-one-answer-can-cost-less-than-preserving-every-solution"></a>

<details>
<summary><strong>What the conditional equivalence says about P versus NP</strong></summary>

<table><tr>
<td width="68" align="center" valign="middle"><a href="research-notes/LockLab-Note-40.pdf#page=5"><img src="docs/note-40.svg" width="56" height="54" alt="Note 40"></a></td>
<td valign="middle"><strong>What a rewrite must preserve determines how far it can compress a formula.</strong> LockLab distinguished three requirements in its representation framework.</td>
</tr></table>

| Requirement | Governing mathematical property |
|---|---|
| Preserving the number of solutions | Arithmetic divisibility |
| Preserving the complete solution set | Affine geometry and Fourier dimension |
| Preserving satisfiability | Decision complexity |

For satisfiability alone, LockLab established a **conditional equivalence** in [Note 41](research-notes/LockLab-Note-41.pdf#page=3). A single deterministic polynomial-time rewrite can achieve logarithmic residual dimension $q=O(\log N)$ for every 3-CNF formula **if and only if P = NP**. The rewrite must preserve satisfiability and produce an explicit residual test that runs in polynomial time.

**P versus NP remains open.** Once the verdict is known, a constant can encode it. The challenge is to construct the representation efficiently for every input.

<strong>Two families with different minima</strong>

In the 17-variable example with 72,097 solutions, keeping the 65,536 solutions with $x$ true and discarding the other 6,561 preserves the SAT verdict. If we later fix $x$ to false, those 6,561 are the only solutions left. [Note 41](research-notes/LockLab-Note-41.pdf#page=4)

In $F_k$, one variable can satisfy every clause. In $G_k$, one variable selects which of two blocks must be all ones. The table gives the minimum residual dimension for each family, with $n$ denoting the number of variables. [Note 40](research-notes/LockLab-Note-40.pdf#page=5)

| What must be preserved | $F_k$ | $G_k$ |
|---|---:|---:|
| Exact solution count | $n$ | $0$ |
| Complete solution set | $n$ | $n$ |
| SAT or UNSAT alone | $0$ | $0$ |

**[Proof and prior findings review](research-notes/LockLab-Notes-40-41-Review.pdf)** · [Proof verification package](research-notes/LockLab-Notes-40-41-Review.zip) · AI-assisted review, pending external peer review.

</details>

<details>
<summary><strong>Six mathematical claims and their assumptions</strong></summary>

<ul>
<li><strong>Exact repair costs.</strong> On 5<i>k</i> + 1 variables, restricted XOR repairs preserve the bits they read. The worst case takes 2<i>k</i> reads. In a fixed direction, the best adaptive average is 1.5<i>k</i> reads under uniform sampling of solutions that must change. Notes <a href="research-notes/LockLab-Note-08.pdf">08</a>, <a href="research-notes/LockLab-Note-09.pdf">09</a></li>
<li><strong>One target for every solution.</strong> The claim covers each fixed positive change budget, even on satisfiable instances where every variable takes both values across solutions. <a href="research-notes/LockLab-Note-10.pdf">Note 10</a></li>
<li><strong>Parity information loss.</strong> For <i>n</i> ≥ 4 with <i>n</i> not divisible by three, the cyclic construction gives 2<sup><i>n</i></sup> formulas with one sorted parity summary. A reader of the original clauses has more information. <a href="research-notes/LockLab-Note-19.pdf#page=6">Note 19</a></li>
<li><strong>The third fixed bit.</strong> The example omits one positive triple. With questions fixing at most two variables, the saved set may include assignments that violate the formula. Questions fixing three variables rule them out. <a href="research-notes/LockLab-Affine-Lower-Bounds.pdf#page=5">Affine review</a></li>
<li><strong>Two measures on one grid.</strong> For a <i>b</i> × <i>b</i> grid, the rank bound is at least 4<i>b</i>². The block size of seven applies to a different procedure on the fixed seven-variable example. Notes <a href="research-notes/LockLab-Note-14.pdf">14</a>, <a href="research-notes/LockLab-Note-15.pdf">15</a></li>
<li><strong>Storage for reusable answers.</strong> One shared reader sees only the question and the saved fixed-length string. The storage bound puts no time limit on preparation or reading. <a href="research-notes/LockLab-Note-43.pdf">Note 43</a></li>
</ul>

</details>

<details>
<summary><strong>Two controlled experiments on repair order and hidden parity</strong></summary>

<ul>
<li><strong>Repair order.</strong> Changing only the order of repair checks in Adaptive reproduced all three split counts on one formula. In Native, the first repair outcome and remaining budget predicted the count on <strong>128 of 128</strong> further shuffles of that same input. Notes <a href="research-notes/LockLab-Note-33.pdf">33</a>, <a href="research-notes/LockLab-Note-39.pdf">39</a></li>
<li><strong>Hidden parity.</strong> Four changed literal occurrences concealed two parity equations and cut immediate decisions from 160 to 46. Rewriting raised completions from <strong>1,054 to 1,120</strong> on that panel. On a separate 1,776-case panel it added no completions and increased mean time by 24.4% on common finishes. Notes <a href="research-notes/LockLab-Note-29.pdf">29</a>, <a href="research-notes/LockLab-Note-30.pdf">30</a></li>
</ul>

</details>

<details>
<summary><strong>Independent benchmark replay · R30</strong></summary>

**Independent benchmark replay** · [R30 verification](research-supplements/r30/) · [Original verification package](research-supplements/r30/LockLab-R30-Independent-Verification.zip) · *Pending independent review*. Four contributed instances were checked against exhaustive assignments; both SCC solvers and checker backends certified the three SAT and one UNSAT decisions on the pinned pre-snapshot revision.

</details>

<a name="research-references"></a>
<a name="7-research-references"></a>
<a name="research-references-and-historical-letters"></a>
<a name="-research-references-and-historical-letters"></a>
<a name="roadmap"></a>

## <img src="docs/section.svg" alt=""> Research references

<details>
<summary><strong>Research reports, verification packages and bibliography</strong></summary>

<img src="docs/section.svg" width="4" height="15" alt=""> **Research and verification**<br>
[Research papers](research-papers/) · [Benchmarks](research-notes/LockLab-Note-36.pdf) · [Research supplements](research-supplements/) · [Interactive research](#interactive-research)  
[Originality shortlist](research-notes/LockLab-Originality-Shortlist.pdf) · [Proof and prior findings review](research-notes/LockLab-Notes-40-41-Review.pdf) · [324-page report · through Note 43](research-notes/LockLab-Full-Studies.pdf) · [Evidence and open claims](research-notes/REVIEW.md) · [Reproduce the results](research-notes/README.md#reproduction)

[Contributions](#potentially-original-contributions) · [Achievements](#research-achievements-at-a-glance) · [Claims and experiments](#mathematical-claims-and-experiments) · [Open questions](#open-research-questions)

**[Historical research supplements](research-supplements/)** · Original intermediate reports, proof sources and verification archives · [Open the interactive research hub](https://helenristov.github.io/pnp-lab/) · [Original HTML files](research-supplements/paper-09/).

[Research library](research-notes/README.md) · [Papers by focus area](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-papers) · [Research roadmap](ROADMAP.md) · [Full bibliography](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-references) · [Cook’s statement of P versus NP](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf)

</details>

<a name="historical-letters"></a>
<a name="8-historical-letters-of-interest"></a>

<details>
<summary><strong>Historical letters · Turing, Nash and Gödel</strong></summary>

- [Alan Turing to Max Newman, circa 1940](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) · Finding and checking proofs.
- [John Nash to the NSA, 1955](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) · How computational effort can grow with key length.
- [Kurt Gödel to John von Neumann, 1956](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) · How quickly a machine might decide whether a proof of a given length exists.

</details>

---

[Web Edition](docs/LockLab-README.html) (download and open in a browser) · [Previous README](https://github.com/helenristov/pnp-lab/blob/caadcbf0a785612b7e36d7c035dda945c1ddb278/README.md) · [Research archive](archive/) · [Back to top](#top)
