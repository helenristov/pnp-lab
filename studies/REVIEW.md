# LockLab · Evidence and open claims

The [original review](../papers/LockLab-Cross-Check.pdf) evaluates 126 claims across Notes 01–25 and 28–30. This addendum summarizes the other published studies. It is a project assessment, with independent review still pending.

| Study | Classification | Scope and limitation |
|---|---|---|
| [26](../papers/LockLab-Note-26.pdf) | Preliminary proof requiring independent review | Finite checks support intermediate steps. The proposed separation depends on graph and probabilistic hypotheses. Note 31 is reserved for this audit. |
| [27](../papers/LockLab-Note-27.pdf) | Experimentally supported observation | Rewriting had different effects on cycles and wheels. A single mean obscures that difference. |
| [32](../papers/LockLab-Note-32.pdf) | Experimentally supported observation | Selection preserved historical recoveries. Genuine but irrelevant equalities triggered extra work. This rules out treating a trigger as a guarantee of a speedup. |
| [33](../papers/LockLab-Note-33.pdf) | Restricted-family theorem | For the specified UNSAT pairs, each changed input clause follows in one inference using a shared implication. Prepending at most four such steps to a shortest DAG resolution proof in either direction bounds the absolute length difference by four. |
| [33 trace](33/LockLab-Note-33-Trace.html) | Experimentally supported observation | Clause order changed the first logged repair obligation and main splits. This gives no bound on total solver work. |
| [34](../papers/LockLab-Note-34.pdf) | Experimentally supported observation | Native improved interface cost. The width change in Native+ recovered a target used for tuning. The RUP evidence establishes the target verdict independently of the timing comparison. |
| [35](../papers/LockLab-Note-35.pdf) | Experimentally supported observation | Both flagships led on completions for one generated confirmation set. They used the same probing policy there. A general advantage remains unestablished. |

The existence of an efficient reduction to logarithmically many residual choices for every input remains unresolved. Neither a fixed-size benchmark nor the restricted proof comparison establishes P = NP.
