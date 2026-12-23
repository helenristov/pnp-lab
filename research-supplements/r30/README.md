# R30 independent verification
**Working research pending independent review.** Recorded 22 December 2026; published 23 December 2026.

Independent replay of Colin Kupitz’s contributed crossbench results. Credit for the original benchmark contribution and replay archive remains with its author. See the [contribution discussion](https://github.com/helenristov/pnp-lab/issues/1) and [archived benchmark DOI](https://doi.org/10.5281/zenodo.25169808).

[Download the original verification package](LockLab-R30-Independent-Verification.zip) · [Reproduction instructions](R30-Reproduction.md) · [Recorded JSON evidence](LockLab-R30-Verification.json) · [Replay script](verify_r30.py)

| Instance | Exhaustive model count | Unified-SCC and Native-SCC (both checker backends) |
|---|---:|---|
| q63_F | 256 | SAT |
| q63_G | 0 | UNSAT |
| q64_F | 256 | SAT |
| q64_G | 256 | SAT |

All four R30 cases yielded a certified binary decision. The recorded benchmark used the **pre-snapshot** commit `7c5cbdcec292effe2f6a905e33349ed1f6cf6798`. The compiled checker median warm-call times were approximately 16–19 microseconds on the four cases. These are historical machine-specific observations, not a current-release benchmark or a universal bound for 3-SAT. The replay package is preserved unchanged; the experiments were not rerun for publication.
