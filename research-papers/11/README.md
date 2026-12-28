# 11 · Checkable certificates for a repair-based SAT engine

**Helena Ristov** · Working paper pending independent review · 28 December 2026 · 5 pages

**[Read the PDF](LockLab-11-Checkable-Certificates.pdf)** · [LaTeX](LockLab-11-Checkable-Certificates.tex)

A proof-logging build of LockLab's released Native engine writes every UNSAT answer as a DPR proof. Each repair becomes one propagation-redundant (PR) line and all other reasoning becomes unit-propagation (RUP) lines. The logging build is built on top of the existing engine; it is not a new solver. To stay within DPR it switches off Gaussian elimination, group flips, depth-1 checks (by default) and the pair pass.

## Main results

- All 1,025 SATLIB and mixed UNSAT cases of the benchmark have proofs checked by two independent checkers, the stand-alone `check_dpr.py` and Heule's dpr-trim. On 1,008 of them the proof is shorter than the stored Glucose proof.
- In a corruption test on 3,563 proofs, `check_dpr.py` never accepted a damaged copy that dpr-trim rejected. The remaining disagreements come from dpr-trim's documented conventions, and none involves an unsound proof.
- A variant that repairs inside the search produces PR steps that no SPR witness can replace.
- A separate cycle-flip prototype gives checked polynomial-size proofs on Tseitin formulas, where the logged engine's proofs grow exponentially.

## Supporting material

Scripts, data and the full design notes are in [`research-notes/repair-proofs/`](../../research-notes/repair-proofs/). The paper's "Reproducing" section lists the scripts to reproduce each table.
