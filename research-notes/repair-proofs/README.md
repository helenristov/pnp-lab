# LockLab repairs as redundancy proof steps

*Working research, 27–28 December 2026. Not independently reviewed.*

LockLab's engines commit a value before splitting when any solution can be *repaired* into one with that value. In proof complexity this idea is called **redundancy**. This folder turns the Native engine's repairs into standard, checkable proof steps, and studies the strength of the resulting proof system.

## Papers

- **[Working paper 11 · Checkable certificates for a repair-based SAT engine](../../research-papers/11/)**: a proof-logging build of the existing engine (not a new solver) writes every UNSAT answer as a DPR proof, checked by two independent checkers.
- **[Working paper 12 · Toward lower bounds for propagation redundancy without new variables](../../research-papers/12/)**: exponential size for narrow PR refutations of random parity systems, progress on an open problem in proof complexity.

## Notes

| Note | Contents |
|---|---|
| [NOTES.md](NOTES.md) | The full design notes and lab log: the repair-to-proof-rule mapping, the literature check, the proof-logging build, every measurement, and the proof system LR with its open questions. |
| [pr-simulation.md](pr-simulation.md) | Simulating PR steps in resolution with closing trees (Paper 12, Section 3). |
| [narrow-pr-localization.md](narrow-pr-localization.md) | The bootstrap, localization and the expansion hypotheses E0–E2 (Paper 12, Sections 4–6). |
| [tseitin-pr-narrow.md](tseitin-pr-narrow.md) | No unit clause is PR on a Tseitin formula; locality of wider witnesses. |
| [one-step-bound.md](one-step-bound.md) | Paper 04's family: the one-step bound and the blocked-clause obstruction (Proposition 11). |
| [engine-paper-draft.md](engine-paper-draft.md) | Earlier Markdown draft of Paper 11, superseded by the PDF. |

## Scripts

| Area | Scripts | Results |
|---|---|---|
| Proof logging | `logging_build.py`, `test_proofs.py`, `bench_proofs.py` | [proofs-summary.md](proofs-summary.md) |
| Checking | `check_dpr.py`, `crosscheck.py`, `corrupt_test.py` | [crosscheck-summary.md](crosscheck-summary.md), [corrupt-summary.md](corrupt-summary.md) |
| Witness discrepancy | `discrepancy.py`, `discrepancy_exact.py`, `discrepancy_scale.py`, `spr_check.py` | [discrepancy-summary.md](discrepancy-summary.md), [spr-check-summary.md](spr-check-summary.md) |
| Parity and Tseitin | `xor_scale.py`, `tseitin_spr.py`, `tseitin_trim.py`, `cycle_flip.py`, `tseitin_pr_brute.py` | [xor-scale-summary.md](xor-scale-summary.md), [cycle-flip-summary.md](cycle-flip-summary.md) |
| Theory checks | `pr_simulation_check.py`, `expansion_check.py`, `blocked_check.py`, `closure_check.py`, `paper04_pr.py` | [pr-simulation-check.txt](pr-simulation-check.txt), [expansion-check.txt](expansion-check.txt) |
| LockLab families | `repo_families.py` | [repo-families-summary.md](repo-families-summary.md) |

Run under Linux or WSL with `g++` and Python 3. The proof-logging build compiles a patched copy of [`solvers/engine/solver/locklab.cpp`](../../solvers/engine/solver/locklab.cpp); the released source is not changed. dpr-trim is optional and used only for cross-checks.
