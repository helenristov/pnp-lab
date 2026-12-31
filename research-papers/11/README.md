# 11 · Checkable certificates for a repair-based SAT engine

**Helena Ristov** · Working paper pending independent review · 28 December 2026 · 5 pages

**[Read the PDF](LockLab-11-Checkable-Certificates.pdf)** · [LaTeX](LockLab-11-Checkable-Certificates.tex)

A proof-logging build of LockLab's released Native engine writes every UNSAT answer as a DPR proof. The build logs propagation-redundant (PR) lines for repair attempts and all other reasoning becomes unit-propagation (RUP) lines. The logging build is built on top of the existing engine; it is not a new solver. To stay within DPR it switches off Gaussian elimination, group flips, depth-1 checks (by default) and the pair pass.

## Main results

- All 1,025 SATLIB and mixed UNSAT cases of the benchmark have proofs checked by two independent checkers, the stand-alone `check_dpr.py` and Heule's dpr-trim. On 1,008 of them the proof is shorter than the stored Glucose proof.
- In a corruption test on 3,563 proofs, `check_dpr.py` never accepted a damaged copy that dpr-trim rejected. In compatibility mode, 53 accepted copies were explicitly rejected by dpr-trim. Removing deletions gave 52 acceptances in that mode. The exception is `uuf50-0381` literal-swap. The original refutations are a separate population.
- A variant that repairs inside the search produces PR steps that no SPR witness can replace.
- A separate cycle-flip prototype gives checked polynomial-size proofs on Tseitin formulas, where the logged engine's proofs grow exponentially.

## December 30 correction

Use midpoint medians for the 20 verified parity cases (6,591 added lines and 4,351 nodes). Positive engine counters and proof lines have separate columns. The 451/457 result measures removal of a whole witness. [Reproduction record and provenance](../../REVIEW-5-12.md).

## Reproducibility addendum · 30 December 2026

[Read the reconciliation](REPRODUCIBILITY.md) · [Run the verification script](../../research-notes/repair-proofs/reconcile_lines.py)

Suppressing the final cleanup registration for successful repairs reproduced all 3,583 archived counts. Both checkers accepted both versions of the 202 affected proofs. All 238 extra deletions followed the empty clause. The exact historical build remains unidentified.

## Supporting material

Scripts, data and the full design notes are in [`research-notes/repair-proofs/`](../../research-notes/repair-proofs/). The paper's "Reproducing" section lists the scripts to reproduce each table. The archived writer is not fully identified. See the linked reproduction record before interpreting total line counts.
