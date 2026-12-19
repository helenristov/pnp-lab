# LockLab Unified and Native: Construction and mathematical foundations of a SAT solver family

**Helena Ristov** · LockLab working paper 03 · 18 December 2026 · 17 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-Unified-and-Native.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/03/LockLab-Unified-and-Native.pdf) · [LaTeX](LockLab-Unified-and-Native.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/03/LockLab-Unified-and-Native-Source.zip)

## When can a solver keep only one branch?

For the clause $x_1 \lor x_2$, the assignment $01$ is a solution. Setting $x_1=1$ turns it into $11$, which is also a solution. This choice is safe for deciding satisfiability even though $x_1$ is not forced. The paper explains how the solver checks transformations like this before committing to a branch.

## How the solver family was built

| Configuration | Construction |
| --- | --- |
| [Unified](../../benchmarks/unified/) | Combines clause propagation, elimination over the two-element field, bounded repair proofs and complete branching. |
| [Unified-256](../../benchmarks/unified-256/) | Uses four 64-bit words per mask and makes the search policy selectable. |
| [Adaptive](../../benchmarks/unified-256-adaptive/) | Adds conditional pair testing at the root on sparse inputs with no extracted equations. |
| [Native](../../solvers/fast.py) | Uses the matched Adaptive build and packs lists of clauses in C++. |
| [Native+](../../solvers/candidate.py) | Raises the number of candidate variables tested below the root from one to sixteen when the sparse pass is entered. |

The worked example changes one signed relation in a five-variable formula. One version has four solutions. The other has none. All four tested builds decide both examples during the initial algebraic step, before the first main search split.

## Supporting notes

[Note 13](../../research-notes/LockLab-Note-13.pdf) describes Unified. [Note 25](../../research-notes/LockLab-Note-25.pdf) studies the adaptive pair pass. [Note 34](../../research-notes/LockLab-Note-34.pdf) and [Note 35](../../research-notes/LockLab-Note-35.pdf) document the Native variants and benchmark protocol.

## Reproduce the comparison

From the repository root, run the first command for the truth tables. The second command builds original Unified, improved Unified-256, Native and Native+ against the [16 source files](sources.sha256) recorded at the [studied revision](https://github.com/helenristov/pnp-lab/tree/ed2a99bb36a6c4acde42eabecb58add5ecf6db9e).

```sh
python3 -B research-papers/03/verify.py --truth-only
python3 -B research-papers/03/verify.py --repo .
```

The full check requires a trusted checkout, CPython with development headers and a C++17 compiler. See the [verification guide](CHECKS.md) and [recorded output](expected.txt). All 48 decisions on twelve small inputs matched exhaustive enumeration, and all 24 returned models passed direct clause checks. The study does not compare runtimes.

To typeset the paper, run `pdflatex LockLab-Unified-and-Native.tex` twice from this folder. The bibliography is included in the LaTeX file.

## Suggested citation

Ristov, Helena. “LockLab Unified and Native: Construction and mathematical foundations of a SAT solver family.” *LockLab Working Paper 03*, 18 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/03>

[All research papers](../) · [All research notes](../../research-notes/README.md) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
