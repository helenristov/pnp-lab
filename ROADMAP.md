# LockLab research roadmap
**18 December 2026** · [Repository](https://github.com/helenristov/pnp-lab) · [Notes 01–30, 32–36 and 39–46](https://github.com/helenristov/pnp-lab/tree/main/research-notes)

## Flagship solvers

LockLab has two flagship SAT solvers.

- **LockLab Native** (Unified-256-Adaptive-Native)
- **LockLab Native+** (Unified-256-Adaptive-Native+)

## Results now available

| Note | Investigation | Decision |
|---|---|---|
| [32](research-notes/LockLab-Note-32.pdf) | Automatic rewrite selection and validation | Retain as experimental. Irrelevant equalities trigger expensive work. |
| [33](research-notes/LockLab-Note-33.pdf) | Equivalent encodings and clause order | Measure repair checks and splits separately. A larger budget helped the traced case without a reliable general gain. |
| [34](research-notes/LockLab-Note-34.pdf) | External SATLIB evaluation, native packing and AIM diagnosis | Keep both flagship configurations available for comparison. |
| [35](research-notes/LockLab-Note-35.pdf) | Fresh benchmark and dense follow-up | Replicate the 250-variable result on independently selected families. |
| [36](research-notes/LockLab-Note-36.pdf) | Native variable ranking | Replicate the ranking effect beyond the 48 dense formulas. |
| [39](research-notes/LockLab-Note-39.pdf) | Projection and prediction | Report measurement costs and performance on cases open after probing. |
| [40](research-notes/LockLab-Note-40.pdf) | Count and model preservation | A single affine representation cannot guarantee logarithmic dimension under either requirement. |
| [41](research-notes/LockLab-Note-41.pdf) | Decision-only rewriting | Seek external review of the [proofs and related work](research-notes/LockLab-Notes-40-41-Review.pdf). P versus NP remains open. |
| [42](research-notes/LockLab-Note-42.pdf) | Exact rank for reusable answers | Seek independent review of the draft and its [affine lower bounds](research-notes/LockLab-Affine-Lower-Bounds.pdf). |
| [43](research-notes/LockLab-Note-43.pdf) | Storage for follow-up questions | Check the exact storage claim against earlier counting results in the [originality shortlist](research-notes/LockLab-Originality-Shortlist.pdf). |
| [44](research-notes/LockLab-Note-44.pdf) | Representation costs | Determine the exact number of additional rows at 103 pins. |
| [45](research-notes/LockLab-Note-45.pdf) | Rank thresholds for ten blocks | Independently check the uniform extension in [Working paper 01](research-papers/01/). |
| [46](research-notes/LockLab-Note-46.pdf) | The 108-pin case | Determine whether rank 501 suffices for arbitrary affine pieces. |

The original plan proposed scaling for Note 34. The actual study examined performance within 256 variables. Larger instances remain open. Note 31 remains reserved for independent review of Notes 17–19 and 26.

## Open work

1. Freeze the two builds and compare on independently selected dense instances across several CPU budgets and machines. Report SAT and UNSAT separately. Preserve unsuccessful trials.
2. Test whether useful probing can be predicted before paying for it. Keep sources and their alternative encodings in the same evaluation split.
3. Audit every graph condition and probability argument in the proposed proof separation. Catalogue counterexamples separately from gaps in the proof.
4. Identify which structures permit polynomial preprocessing with at most logarithmically many residual choices. Test the assumptions on both satisfiable and unsatisfiable inputs.
5. Validate bit boundaries, model reconstruction and resource use before scaling beyond 256 variables.

## Decision rules
Run independent proof review alongside solver evaluation when possible. Keep a fixed baseline, verify returned models, document UNSAT evidence and count timeouts separately. Require independent validation before changing defaults. Treat restricted bounds and observed speedups as separate claims. Neither establishes a polynomial-time guarantee for general SAT.

## Starting evidence
[Note 27](https://github.com/helenristov/pnp-lab/tree/main/benchmarks/note-27) reports opposite effects on cycles and wheel coloring. [Notes 29–30](https://github.com/helenristov/pnp-lab/tree/main/benchmarks/unified-256-rewrite) report 66 recovered encodings from 20 source instances, with 24.4% overhead on the wider control set. The outstanding practical question is whether the cost of recognizing useful structure is justified.
