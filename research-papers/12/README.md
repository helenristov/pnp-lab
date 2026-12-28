# 12 · Toward lower bounds for propagation redundancy without new variables

**Exponential size for narrow PR refutations of random parity systems**

**Helena Ristov** · Working paper pending independent review · 28 December 2026 · 12 pages

**[Read the PDF](LockLab-12-Toward-PR-Lower-Bounds.pdf)** · [LaTeX](LockLab-12-Toward-PR-Lower-Bounds.tex)

No superpolynomial lower bound is known for propagation redundancy without new variables (PR⁻). Podgorski's recent preprint proves one for the subsystem SPR⁻ on random 4-regular 3-XOR systems and leaves PR steps of large discrepancy open. This paper takes the next step.

## Main results

- **Simulation of PR steps.** The cost of simulating a PR step in resolution is the size of a *closing tree*, not the witness's discrepancy. This answers Podgorski's Remark 3.4(3).
- **Localization at every step.** On expanding full-rank parity systems, a bootstrap argument shows that every narrow PR clause has a cheap witness, at any step of the refutation.
- **Unconditional bound.** On Podgorski's random family, conditioned on simplicity, every DPR⁻ refutation that never deletes an input clause and whose non-RUP PR clauses have width at most (ln *n*)/25 − 2 needs 2<sup>*cn* − *o*(*n*)</sup> lines.
- **Side results.** No unit clause is PR on a Tseitin formula over a cubic graph of girth at least 5. On random-like 3-CNF, narrow blocked clauses that are not RUP exist, so width-based criteria cannot give growing bounds there.

## Scope

The bound is asymptotic: its constant c ≈ 1.13·10⁻¹² comes from Podgorski's expansion lemma, and the width range is non-trivial only for very large *n*. It covers narrow PR clauses only, keep-F refutations only, and not Tseitin formulas. The paper and the preprint it builds on are both unreviewed.

## Supporting material

The proofs were developed in [`pr-simulation.md`](../../research-notes/repair-proofs/pr-simulation.md), [`narrow-pr-localization.md`](../../research-notes/repair-proofs/narrow-pr-localization.md), [`tseitin-pr-narrow.md`](../../research-notes/repair-proofs/tseitin-pr-narrow.md) and [`one-step-bound.md`](../../research-notes/repair-proofs/one-step-bound.md). Small-case checks: [`pr_simulation_check.py`](../../research-notes/repair-proofs/pr_simulation_check.py) and [`expansion_check.py`](../../research-notes/repair-proofs/expansion_check.py).
