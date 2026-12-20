# Model repairs and 2-SAT without branching

**Helena Ristov** · LockLab working paper 06 · 19 December 2026 · 20 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-Repair-Verification.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification.pdf) · [LaTeX](LockLab-Repair-Verification.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification-Source.zip)

On a [connected 2-SAT instance](../../solvers/scc/examples/connected-w7-k16.cnf) with 118 variables and 568 clauses, four clauses suffice to exhibit a contradiction. Unified and Native each visited **131,071 main search nodes**. [Unified-SCC](../../solvers/scc/unified_scc.py) and [Native-SCC](../../solvers/scc/native_scc.py) return the contradiction before the first branch. The original programs remain available for comparison.

## What the paper establishes

| Pages | Question | Evidence |
| --- | --- | --- |
| 1–9 | Do the recorded repairs preserve a solution? | On 164 formulas, Unified and Native accepted 77 repairs. Two checkers verified the images of all 921 discarded models in those runs. The tests also include two control builds. |
| 10–15 | Can an easy 2-SAT contradiction cause exponential search? | The paper derives an exact main-call count of $2^{k+1}-1$ for the specified families and original policies with $k$ groups. It distinguishes a scalable version of the policies from the fixed-size builds. |
| 16–18 | Will the new solvers always decide 2-SAT before branching? | A proof covers satisfiable and unsatisfiable formulas, including empty and unit clauses. It accounts for input processing, graph traversal and the cost of writing a model. |
| 19 | Do the implementations match the analysis? | Across 408 paired runs, the total main search count fell from 2,691,127 to zero. Each of three configurations also passed 262,144 small exhaustive cases and 512 comparisons on inputs with three-literal clauses. |
| 20 | How can readers replicate the work? | [Verification instructions](CHECKS.md), [recorded evidence](results/), [original search counts](baseline/) and [SCC tests](../../solvers/scc/tests/). |

## Scope of the guarantee

Both new entry points use the classical strongly connected components test on **every formula of width at most two**. On parsed input with $n$ declared variables and $m$ clauses, the paper gives an $O(1+n+m)$ word-RAM bound for the full answer. The decision-only method also handles sparse variable labels in time polynomial in the encoded input length. Writing a full key takes space proportional to the declared variable count.

When a clause has three literals, the new entry points use the corresponding original solver under its existing input limits. The paper leaves polynomial time for arbitrary 3-SAT and the P versus NP question open. The repair audit concerns the observed runs. The all-input proof covers the new 2-SAT path.

## Reproduce the checks

From the repository root or the extracted source package, run the offline repair audit and one example with Python 3.10 or later.

```sh
python3 -B research-papers/06/verify.py
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/connected-w7-k16.cnf --json
```

[Full verification guide](CHECKS.md) · [Run both solvers](../../solvers/scc/) · [All 408 before-and-after comparisons](../../solvers/scc/tests/before-after.csv)

To rebuild the PDF, run these commands in this directory with a standard LaTeX installation.

```sh
pdflatex -halt-on-error LockLab-Repair-Verification.tex
pdflatex -halt-on-error LockLab-Repair-Verification.tex
```

## Suggested citation

Ristov, Helena. “Model repairs and 2-SAT without branching.” *LockLab Working Paper 06*, 19 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/06>

[Paper 03 · How Unified and Native were built](../03/) · [All research papers](../) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
