# Formal verification of Unified-SCC and Native-SCC

**Helena Ristov** · LockLab working paper 07 · Revised 20 December 2026 · 22 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-07-Formal-Verification.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/07/LockLab-07-Formal-Verification.pdf) · [LaTeX](LockLab-07-Formal-Verification.tex) · [Full verification package (ZIP)](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/07/LockLab-07-Review-Package.zip)

What happens when [Unified-SCC](../../solvers/scc/unified_scc.py) or [Native-SCC](../../solvers/scc/native_scc.py) cannot certify a binary representation? The opening example gives two formulas whose checks both fail. One has a solution and the other has none. The original search engine must still tell them apart.

**The central result** · The [Coq proof](LockLab07Execution/Bridge.v) shows that if a finite fallback execution in the operational model returns UNSAT, the original formula has no satisfying assignment. This holds even when Native rewrites the input before search.

**What remains open** · Section 20 asks whether every such return from the actual Python and compiled C++ implementations satisfies the assumptions of that model. The proof covers the model. The implementation checks give evidence on specific runs. The paper makes no polynomial-time claim for arbitrary 3-SAT.

## What changed in Section 20?

The [verification follow-up](follow-up/) characterizes when the model admits a matching rejection and proves a stronger property of watch-list registration. It rechecks **274 negative returns** from the existing panel. These calls are already part of the 9,438 decisions. The universal connection to compiled executions remains open.

[Two-page reading guide](follow-up/LockLab-07-Reading-Guide.pdf) · [Follow-up evidence](follow-up/evidence/summary.json) · [Replay instructions](follow-up/REPLAY.md) · [Original Paper 07](https://github.com/helenristov/pnp-lab/tree/edcab0763b8526be68042b25bc86f5247a5d9efe/research-papers/07)

Section 20.2 connects the repair guarantee in Lemma 8 to [Paper 08](../08/), which measures how much search the two solvers avoid on restricted families. The statements of both main theorems remain unchanged.

## What the paper establishes

| Pages | Question | Evidence |
| --- | --- | --- |
| 1–4 | What does a failed check tell us? | Two worked examples, the decision contract, binary certification and the optional Native rewrite. |
| 5–9 | How can a solver discard a branch without losing its last solution? | A repair maps each discarded solution to a retained one. Different guard values may use different maps. |
| 10–12 | Do the specified procedures terminate and return correct answers? | Theorem 1 proves total correctness under the stated input and execution assumptions. Section 12 examines how the implementations represent the mathematical objects. |
| 13–17 | Can a modeled fallback wrongly return UNSAT? | Theorem 2 excludes this outcome. The proof follows a rejection through the search stack, the ordered input rows and the public wrapper. |
| 18–19 | What did the actual programs do? | [All 9,438 decisions](checks/combined.json) agreed with the reference checks. All 9,110 keys satisfied the original clauses. Of 328 negative replies, 274 followed a certificate decline. |
| 20–22 | What still needs verification? | The missing implication for real executions, related work and the exact revisions needed to reproduce the results. |

## Review the evidence

| Start here | What to inspect |
| --- | --- |
| [Proof index](proof-index.md#executionbridge) · [Complete Coq source](LockLab07Execution/LockLab07Execution.v) | The 43 modules contain 361 lemmas, 142 theorems and one corollary. Start with `ExecutionBridge.no_false_unsat` for the conclusion and `ExecutionBridge.Run` for its premises. |
| [Dependency reports](LockLab07Execution/results/coq.log) · [Summary](LockLab07Execution/results/coq.json) | All 257 reports were closed under the global context. The explicit hypotheses in the theorem statements still apply. |
| [Implementation checks](LockLab07Execution/) · [Recorded results](LockLab07Execution/results/source.json) | Nine checks compare the modeled operations with the pinned source and selected executions. |
| [Primary panel](checks/observations.csv) · [Additional cases](checks/branches.csv) · [Sanitizer log](checks/ubsan.log) | The 9,342 primary calls and 96 additional calls reuse some formulas across configurations. The instrumented repeat is counted separately. |

## Reproduce the checks

[Follow the verification guide](CHECKS.md) for instructions to build the PDF, replay Coq and repeat the implementation checks. The [ZIP](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/07/LockLab-07-Review-Package.zip) includes the revised paper, proofs, follow-up, scripts, recorded results and the exact solver snapshot from [revision 476670a](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141). The proof replay works independently of the solver installation.

From a repository checkout, verify the files with the following commands.

```sh
cd research-papers/07
sha256sum -c SHA256SUMS
```

## Suggested citation

Ristov, Helena. “Formal verification of Unified-SCC and Native-SCC.” *LockLab Working Paper 07*, 20 December 2026. Pending independent review. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/07>

[Paper 03 · Solver construction](../03/) · [Paper 06 · Repairs and certification](../06/) · [Paper 08 · Model repair and search](../08/) · [All research papers](../) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
