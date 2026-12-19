# Projective 3-SAT: Unique-extension reductions and lower bounds on representation cost

**Helena Ristov** · LockLab working paper 02 · 18 December 2026 · 25 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-Projective-3SAT.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/02/LockLab-Projective-3SAT.pdf) · [LaTeX](LockLab-Projective-3SAT.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/02/LockLab-Projective-3SAT-Source.zip)

## Can the initialization cost be shared?

In the binary projective space used here, each line contains three points. Each point carries a Boolean variable and each line carries a clause. The geometry fixes which variables occur together. The construction uses the signs of the literals to encode the input. The geometry can grow with the size of the formula.

**Unique extension** means that every source solution has exactly one completion to the auxiliary variables, and every target solution reads back to a source solution. This lets the reduction preserve the number of solutions as well as satisfiability.

For the edit problem, one edit changes the signing of one line, regardless of how many of its signs change. The paper defines $R(m)$ as the worst-case minimum number of edits needed for $m$ source clauses, each on three distinct variables.

| Question | Result in the working paper |
| --- | --- |
| How many edits are needed for one clause in the worst case? | $R(1)=4$ |
| What bounds hold for every positive $m$? | $m+1 \le R(m) \le 7m$ |
| Can a fixed number of extra edits cover all sizes? | No. The computer-assisted bound gives $\liminf_{m\to\infty} R(m)/m \ge 1+(3/22)\log_3(3/2)$, approximately 1.05033. |

These edit bounds apply to the reference signing and direct coordinate readout in Section 2. They leave the optimal asymptotic rate open. They give no lower bound on the time needed to decide SAT.

## Supporting material

[Note 03, pp. 5–6](../../research-notes/LockLab-Note-03.pdf#page=5) introduces the projective construction. The [original encoder](../../experiments/safe-dial/geometry.py) supplies the reference example. Sections 6–8 and Appendices C–E of the paper explain how the finite calculations enter the proofs.

## Check the calculations

From the repository root, run the [verification suite](verify.py) with Python 3.10 or later and assertions enabled.

```sh
python3 -B research-papers/02/verify.py
```

The eight programs use the standard library and compare their results with the [recorded outputs](expected/). The [verification guide](CHECKS.md) describes the finite cases and what still depends on mathematical argument. A successful run ends with `All 8 verification programs matched the recorded output.`

To typeset the paper, run `pdflatex LockLab-Projective-3SAT.tex` twice from this folder. The bibliography is included in the LaTeX file.

## Suggested citation

Ristov, Helena. “Projective 3-SAT: Unique-extension reductions and lower bounds on representation cost.” *LockLab Working Paper 02*, 18 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/02>

[All research papers](../) · [All research notes](../../research-notes/README.md) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
