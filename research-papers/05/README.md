# Model Counts and Affine Compression in Connected 3-CNF

**Helena Ristov** · LockLab working paper 05 · 18 December 2026 · 17 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-Model-Counts-and-Affine-Compression.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/05/LockLab-Model-Counts-and-Affine-Compression.pdf) · [LaTeX](LockLab-Model-Counts-and-Affine-Compression.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/05/LockLab-Model-Counts-and-Affine-Compression-Source.zip)

A connected strict 3-CNF formula on nine variables can have **341 or 352 satisfying assignments**. It cannot have any of the ten counts between them. One example at 341 has a common literal in every clause. Setting that literal to true immediately satisfies the formula, yet both exact representations studied here require all nine dimensions.

## What the paper establishes

| Pages | Result |
| --- | --- |
| 1–2 | The nine-variable gap and a worked example explaining why a high representation cost can coexist with an easy decision. |
| 3–4 | Exact affine costs for preserving a model count or an entire model set, and the possible dimensions for arbitrary nonempty Boolean relations of a fixed size. |
| 5–9 | For every $n \ge 8$, the largest attainable count strictly below $11 \cdot 2^{n-4}$ is $21 \cdot 2^{n-5}+5$. The paper characterizes equality for $n \ge 9$. |
| 10–13 | A classification of the attainable counts and exact model-set dimensions at densities of at least $11/16$ in the stated range. |
| 14–15 | A nine-variable census and three supporting checks, with complete transcripts. |
| 16–17 | The conditional equivalence with P = NP, its assumptions, and the remaining questions. |

The gap requires clauses on three distinct variables, every variable occurring, and a connected clause–variable incidence graph. Removing connectivity permits **343** models on nine variables through three disjoint clauses.

## Why this matters for P versus NP

A decision procedure only needs to determine whether at least one solution exists. The paper explains why the lower bounds for exact counts and exact model sets give no running-time lower bound for unrestricted SAT solvers.

Section 16 restates the equivalence from [Note 41](https://github.com/helenristov/pnp-lab/blob/main/research-notes/LockLab-Note-41.pdf). For arbitrary 3-SAT inputs of bit length $N$, suppose a single deterministic polynomial-time procedure produces a polynomial-size test on $O(\log N)$ bits. The test must be uniformly evaluable in polynomial time and accept some input exactly when the original instance is satisfiable. Existence of such a procedure is equivalent to P = NP. **This paper leaves that question open.**

Section 17 also identifies two limits of the classification. The general connected case below the specified density range remains incomplete. Requiring every variable to be essential to the Boolean function changes the hypotheses. Independent review of the proofs and assessment of priority are pending.

## Supporting material

[Note 40](../../research-notes/LockLab-Note-40.pdf) and [Note 41](../../research-notes/LockLab-Note-41.pdf) introduce the preservation requirements. See the [proof and prior findings review](../../research-notes/LockLab-Notes-40-41-Review.pdf) and the [verification guide](checks/CHECKS.md) for the scope of the results and checks.

## Reproduce the checks

From this directory, use Python 3.10 or later and a C++20 compiler. The [runner](verify.py) compiles in a temporary directory and compares the complete output of each check with its reference transcript.

```sh
python3 -B verify.py
```

To rebuild the PDF, run these commands with a standard LaTeX installation.

```sh
pdflatex -halt-on-error LockLab-Model-Counts-and-Affine-Compression.tex
pdflatex -halt-on-error LockLab-Model-Counts-and-Affine-Compression.tex
```

## Suggested citation

Ristov, Helena. “Model Counts and Affine Compression in Connected 3-CNF.” *LockLab Working Paper 05*, 18 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/05>

[All research papers](../) · [All research notes](../../research-notes/README.md) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
