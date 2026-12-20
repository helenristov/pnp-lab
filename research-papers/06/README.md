# Model repairs and 2-SAT without branching

**Helena Ristov** · LockLab working paper 06 · 19 December 2026 · 29 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-Repair-Verification.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification.pdf) · [LaTeX](LockLab-Repair-Verification.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification-Source.zip)

On a [connected 2-SAT instance](../../solvers/scc/examples/connected-w7-k16.cnf) with 118 variables and 568 clauses, four clauses suffice to exhibit a contradiction. Unified and Native each visited **131,071 main search nodes**. [Unified-SCC](../../solvers/scc/unified_scc.py) and [Native-SCC](../../solvers/scc/native_scc.py) return the contradiction before the first branch. The original programs remain available for comparison.

**New in this revision** · The [compiled checker](../../solvers/scc/certfast.cpp) is now an optional backend in both solvers. The compiled versions beat their original engines in eight of ten groups in the six-order comparison. The two remaining groups were fallback controls and repair cases. The Native repair result changed direction in the separate paired follow-up. [Performance comparison](../../solvers/scc/tests/backends/summary.csv) · [Previous revision](https://github.com/helenristov/pnp-lab/tree/4436239da44a4c71dbe44f4b1d41ea62b0228597/research-papers/06/)

**Binary certification** · Both SCC solvers check the original three-literal input for an equivalent 2-CNF. On the [69-variable example](../../solvers/scc/examples/chain16-strict.cnf), 200 derived binaries cover all 408 triples. Main calls fell from **131,071 to zero** in each solver. Sections 20–24 give the proofs, limits and integrated tests. [Earlier 2-SAT release](https://github.com/helenristov/pnp-lab/tree/76b555e0324bdb485bb42875f58109fabfca521b/research-papers/06)

## What the paper establishes

| Pages | Question | Evidence |
| --- | --- | --- |
| 1–9 | Do the recorded repairs preserve a solution? | On 164 formulas, Unified and Native accepted 77 repairs. Two checkers verified the images of all 921 discarded models in those runs. The tests also include two control builds. |
| 10–15 | Can an easy 2-SAT contradiction cause exponential search? | The paper derives an exact main-call count of $2^{k+1}-1$ for the specified families and original policies with $k$ groups. It distinguishes a scalable version of the policies from the fixed-size builds. |
| 16–18 | Will the new solvers always decide 2-SAT before branching? | A proof covers satisfiable and unsatisfiable formulas, including empty and unit clauses. It accounts for input processing, graph traversal and the cost of writing a model. |
| 19 | Do the implementations match the analysis? | Across 408 paired runs, the total main search count fell from 2,691,127 to zero. Each of three configurations also passed 262,144 small exhaustive cases and 512 comparisons on inputs with three-literal clauses. |
| 20–21 | When is the binary representation exact? | Direct coverage and logical implication preserve the complete solution set. A four-variable counterexample shows where the chosen representation fails. |
| 22 | Can the contradiction be checked against the input? | Four implications trace back to eight original triples on the 69-variable case. |
| 23 | How many cases does each test recognize? | A [truth-table census](../../solvers/scc/tests/coverage/census.csv) covers all nonempty sets of up to six strict clauses on four variables. |
| 24 | Do the solvers choose the right path? | Each certified 4,303 strict inputs directly and 6,624 by implication. All 608 fallback controls per solver reached the original engine. |
| 25 | How did the Python checker perform? | [Eight trials per group](../../solvers/scc/tests/coverage/runtime.csv) compare all four solvers. On the 69-variable contradiction the SCC versions were about 152× and 118× faster. On the corresponding satisfiable case the originals finished sooner. |
| 26 | Why do the two implementations agree? | One packed record per triple preserves the same pairs, clause sources and polynomial bounds. |
| 27 | How much does C++ change elapsed time? | [Six trial orders](../../solvers/scc/tests/backends/trials.csv) compare original, Python SCC and C++ SCC on the same inputs. |
| 28 | What overhead remains? | [Paired timings](../../solvers/scc/tests/backends/paired.csv), [30,521 comparisons per backend](../../solvers/scc/tests/backends/verification.txt) and boundary tests. |
| 29 | How can readers replicate the work? | [Verification instructions](CHECKS.md), [recorded evidence](results/), [original search counts](baseline/) and [SCC tests](../../solvers/scc/tests/). |

## Scope of the guarantee

Both new entry points use the classical strongly connected components test on **every formula of width at most two**. On parsed input with $n$ declared variables and $m$ clauses, the paper gives an $O(1+n+m)$ word-RAM bound for the full answer. The decision-only method also handles sparse variable labels in time polynomial in the encoded input length. Writing a full key takes space proportional to the declared variable count.

For inputs with triples let $M=m+1$ and let $u$ count triples without direct coverage. The decision bounds on parsed input are $O(M\log(2M))$ for direct coverage and $O(M\log(2M)+uM)$ for logical implication. These include extraction, checking and the SCC decision. A full assignment adds $O(n)$ output cost.

An unsuccessful check means this particular candidate is insufficient. The original engine then receives the original input under its existing limits. The paper leaves polynomial time for arbitrary 3-SAT and P versus NP open. Independent review is pending.

## Reproduce the checks

From the repository root or the extracted source package, run the offline repair audit and two examples with Python 3.10 or later.

```sh
python3 -B research-papers/06/verify.py
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --decision-only
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --json
```

To compare the optional compiled backend, follow the [build and timing instructions](CHECKS.md#7-compare-the-python-and-c-backends). The default uses Python when the extension is absent.

[Full verification guide](CHECKS.md) · [Run both solvers](../../solvers/scc/) · [All 408 before-and-after comparisons](../../solvers/scc/tests/before-after.csv)

To rebuild the PDF, run these commands in this directory with a standard LaTeX installation.

```sh
pdflatex -halt-on-error LockLab-Repair-Verification.tex
pdflatex -halt-on-error LockLab-Repair-Verification.tex
```

## Suggested citation

Ristov, Helena. “Model repairs and 2-SAT without branching.” *LockLab Working Paper 06*, 19 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/06>

[Paper 03 · How Unified and Native were built](../03/) · [All research papers](../) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
