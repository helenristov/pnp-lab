# Easy model recovery and hard first substitutions in 3-CNF

**Helena Ristov** · LockLab working paper 04 · 18 December 2026 · 15 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-First-Substitutions.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/04/LockLab-First-Substitutions.pdf) · [LaTeX](LockLab-First-Substitutions.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/04/LockLab-First-Substitutions-Source.zip)

## How hard is it to certify the first simplification?

Suppose you know the only satisfying assignment of a formula. You can check it by reading each clause. If you want to simplify the formula, you may also need to prove that the change preserves every assignment to the remaining variables that can be extended to a solution.

This paper gives a family of strict 3-CNF formulas where linear algebra recovers the unique solution. For the allowed first substitutions, proving even one of the new clauses by ordinary resolution with weakening requires an exponentially long proof.

| Question | Result in the working paper |
| --- | --- |
| Which substitutions are covered? | Replace $s$ variables simultaneously, where $1 \le s \le \lfloor n/8 \rfloor$. Each replacement is a constant or a surviving variable, possibly negated. |
| How many new clauses appear? | Replacing $s$ variables produces more than $21s/10$ distinct new clauses, even before checking validity. |
| When does the proof bound apply? | For every valid substitution in this range, each new clause individually requires exponentially many resolution lines. The proof may reuse earlier lines. |
| What remains outside the bound? | Other ways to certify a simplification, larger substitutions and the running time of unrestricted SAT solvers. |

Theorem 1 states the result. Sections 7–8 establish the simultaneous existence claims. Sections 9–11 count the new clauses, prove the resolution lower bound and explain model recovery. Sections 12–13 compare prior results and other proof systems. The paper makes no claim to resolve P versus NP.

## Supporting material

[Note 17](../../research-notes/LockLab-Note-17.pdf) introduces the question. Its [mathematical appendix](../../experiments/safe-moves/PROOFS.md) and the [proof audit in Note 26](../../research-notes/LockLab-Note-26.pdf) document the earlier argument.

## Reproduce the checks

Run the [verification script](checks/verify.py) from the repository root with Python 3.10 or later and assertions enabled. It uses only the standard library.

```sh
python3 -B research-papers/04/checks/verify.py
```

A successful run ends with `PASS`. Compare the full [recorded output](checks/expected.txt) with your results. The [verification guide](checks/CHECKS.md) describes the numerical bounds, local patterns and two explicit derivations. These finite checks supplement the proof for general formula sizes.

To typeset the paper, run `pdflatex -halt-on-error LockLab-First-Substitutions.tex` twice from this folder. The bibliography is included in the LaTeX file.

## Suggested citation

Ristov, Helena. “Easy model recovery and hard first substitutions in 3-CNF.” *LockLab Working Paper 04*, 18 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/04>

[All research papers](../) · [All research notes](../../research-notes/README.md) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
