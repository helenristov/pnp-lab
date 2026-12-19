# LockLab · Evidence and open claims

The [original review](LockLab-Cross-Check.pdf) evaluates 126 claims across Notes 01–25 and 28–30. This addendum summarizes the other published studies. It is a project assessment, with independent review still pending.

The [originality shortlist](LockLab-Originality-Shortlist.pdf) compares ten mathematical claims and two controlled experiments with earlier work. Its rankings reflect how distinctive and checkable each claim appears. The entries below describe the evidence for each study.

| Study | Classification | Scope and limitation |
|---|---|---|
| [26](LockLab-Note-26.pdf) | Preliminary proof requiring independent review | Finite checks support intermediate steps. The proposed separation depends on graph and probabilistic hypotheses. Note 31 is reserved for this audit. |
| [27](LockLab-Note-27.pdf) | Experimentally supported observation | Rewriting had different effects on cycles and wheels. A single mean obscures that difference. |
| [32](LockLab-Note-32.pdf) | Experimentally supported observation | Selection preserved historical recoveries. Genuine but irrelevant equalities triggered extra work. This rules out treating a trigger as a guarantee of a speedup. |
| [33](LockLab-Note-33.pdf) | Restricted-family theorem | For the specified UNSAT pairs, each changed input clause follows in one inference using a shared implication. Prepending at most four such steps to a shortest DAG resolution proof in either direction bounds the absolute length difference by four. |
| [33 trace](LockLab-Note-33-Trace.html) | Experimentally supported observation | Clause order changed the first logged repair obligation and main splits. This gives no bound on total solver work. |
| [34](LockLab-Note-34.pdf) | Experimentally supported observation | Native improved interface cost. The width change in Native+ recovered a target used for tuning. The RUP evidence establishes the target verdict independently of the timing comparison. |
| [35](LockLab-Note-35.pdf) | Experimentally supported observation | Both flagships led on completions for one generated confirmation set. They used the same probing policy there. A general advantage remains unestablished. |
| [36](LockLab-Note-36.pdf) | Experimentally supported observation | Native completed 41 of 48 dense cases. Simpler ranking completed 26. These panels share one generator. |
| [39](LockLab-Note-39.pdf) | Projection identity and experiments | Residual image size is exact for the stated affine decomposition. A smaller dimension did not guarantee lower CPU cost. |
| [40](LockLab-Note-40.pdf) | Restricted impossibility | Preserving the exact count or projected set in a single affine representation can require linear residual dimension. |
| [41](LockLab-Note-41.pdf) | Conditional equivalence | A polynomial-time universal decision-only rewrite to logarithmic dimension under the explicit output conditions is equivalent to P = NP. |
| [Affine review](LockLab-Affine-Lower-Bounds.pdf) | Representation bound in a working draft | On the one-piece example, allowing a third fixed bit raises the minimum rank from zero to the full dimension. The bound depends on which questions the representation must answer. |
| [42](LockLab-Note-42.pdf) | Exact bound for a restricted family, working draft | In the 1,024-bit example the optimal worst-case rank increases from 500 to 501 when the question limit reaches 102 bits. The bound assumes at most 1,024 fixed affine pieces. |
| [43](LockLab-Note-43.pdf) | Information bound in a working draft | For sufficiently large inputs, an entirely satisfiable family matches the storage cost of general 3-CNF for questions fixing up to three bits. The reader has no other access to the formula. This measures storage and places no limit on reading time. |
| [44](LockLab-Note-44.pdf) | Bounds for disjoint blocks | The example at 103 pins requires 376–381 additional witness rows. The exact number remains open in this note. |
| [45](LockLab-Note-45.pdf) | Computer-assisted proof for ten blocks | With 102 bits per block, the minimum rank is 501 at 107 pins, 502 at 109, 503 at 110 and 505 at 111. |
| [46](LockLab-Note-46.pdf) | Necessary conditions and restricted exclusions | At 108 pins the minimum remains 501 or 502. Ruling out the six-linear-form construction does not exclude arbitrary affine pieces. |
| [Working paper 01](../research-papers/01/) | Generalization awaiting independent review | For ten blocks of even size `r ≥ 102` and at most 1,024 pieces, the paper gives thresholds from 10 through `2r − 1` with `r + 6` open. Appendix A gives a rational interval certificate. |

[Read the eight-page proof and prior findings review](LockLab-Notes-40-41-Review.pdf) · [Verification package](LockLab-Notes-40-41-Review.zip). This is an AI-assisted assessment. External peer review and priority remain open.

The existence of an efficient reduction to logarithmically many residual choices for every input remains unresolved. Neither a fixed-size benchmark nor the restricted proof comparison establishes P = NP.
