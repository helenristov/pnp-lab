# LockLab 07 · From public UNSAT returns to the engine

**Follow-up investigation · 20 December 2026 · Working findings pending independent review**

[Two-page reading guide](LockLab-07-Reading-Guide.pdf) · [Published Paper 07](https://github.com/helenristov/pnp-lab/tree/edcab0763b8526be68042b25bc86f5247a5d9efe/research-papers/07) · [Section 20](https://github.com/helenristov/pnp-lab/blob/edcab0763b8526be68042b25bc86f5247a5d9efe/research-papers/07/LockLab-07-Formal-Verification.pdf#page=20)

**Status.** The universal implication for deployed executions remains open. This supplement gives a necessary and sufficient condition for the existing model to admit a matching rejection, proves one local property of clause registration, and checks real calls. It keeps the solver code and the published proof unchanged.

## 1. What the claim requires

Fix an actual finite call that receives an admissible signed formula, gets a normal decline from certification and returns UNSAT. The question in Section 20 is whether there exists a matching instance of `ExecutionBridge.Run` at the same build, declared count, input, container kind, cache state and options. A stronger question asks whether an explicit projection of the particular machine history gives a derivation whose corresponding operations happened in that order. The existing predicate does not take a machine history as an argument. It permits some choices of internal behavior.

**A shorter criterion.** In [EngineCriterion.v](EngineCriterion.v), `run_iff` proves the following equivalence. A modeled negative run exists exactly when both conditions hold.

1. The input is normal in the sense of the existing formalization. The selected build and option agree, the variable count is positive and within the policy limit, and there are at most 100,000 input rows. Paper 07 separately requires admissible 3-CNF inputs. The formal predicate for normality checks index bounds and distinctness within rows.
2. The modeled engine admits a finite path ending in false on the canonical ordered readback of the rows for that route. The optional Native rewrite must also have a valid `AdapterLink.Run` from the original formula to the rows used for packing.

| Route | Formula used to obtain those rows | Mask width |
| --- | --- | ---: |
| Unified 64 | Original | 64 |
| Unified 128 | Original | 128 |
| Native Fast | Original, using the direct packer for lists | 256 |
| Native Adapter | Output justified by the rewrite relation | 256 |

**Proof.** In the forward direction, the wrapper theorem recovers the gate, size limits and invocation. The write theorem fixes both count and memory. The loader theorem forces an engine callback returning false, and its readback theorem fixes the order and identity of the rows. In the reverse direction the earlier constructive packing lemma writes those rows. Given the required false engine path, the earlier loader reachability theorem supplies an admissible loader history. The wrapper equivalence then supplies a modeled run. The two arguments retain the optional adapter witness in both directions.

The theorem `exact_obligations` quantifies over an arbitrary type of events and predicate selecting actual returns. It proves that the target implication is equivalent to establishing the two conditions for each selected event. No operational semantics of CPython or of optimized C++ is hidden inside that predicate. There is no theorem here proving the conditions for an arbitrary actual return.

The cache flag can change the wrapper history without changing whether a modeled run exists. The Unified trace flag also leaves membership unchanged. The Native rewrite flag is different because it selects a route. These statements concern existence in the model. They give no license to ignore cache effects, diagnostic code or memory writes in an implementation proof.

## 2. A concrete difference between allowed and actual behavior

A watch list records which clauses to revisit after a bit is assigned. The original `ExtendLink.Load` permits every clause to have zero recorded indices. One can therefore construct an empty table for any list of clauses. This does not say that an empty table always yields a complete modeled rejection. It concerns the registration relation alone.

The new [WatchRefinement.v](WatchRefinement.v) models an insertion by repeatedly selecting a set bit of a clause's support, appending the clause to the bucket for that index and sign, then clearing that one bit. The process stops only when the support is empty. For every finite list of bounded masks, such a construction exists. The theorem `ordered` proves that each final bucket equals the ordered filter of the inserted clauses for that literal. Repeated clauses stay repeated. The theorem `projects` shows that every such construction is admitted by the old registration relation. The theorem `strict` proves that if any clause contains a literal, the empty table allowed by the old relation cannot arise from this stricter construction.

This is a one-way refinement. It identifies a choice that the model allows and the implementations do not need. It supplies no counterexample to actual executions fitting the model and no evidence of a false UNSAT answer.

**The four-row example.** With rows (−1), (−2), (−3), (1, 2, 3), all three builds registered six occurrences, one each at addresses 0 through 5. The compiled test harness observed a negative decision with zero main search nodes. A check which only required the older watch-loading predicate would also allow zero registrations.

| Separate checks on the watch loop | Result | Scope |
| --- | --- | --- |
| [Coq](WatchRefinement.v) | Every completed construction has exactly the ordered buckets described above. | Inductive transitions over natural positions and functional tables. |
| [Bit-vector checks](word/README.md) | At all three widths the counterexample queries were UNSAT. The domain and deliberately incorrect sign controls were SAT. | The manually translated word operations for a nonzero support and arbitrary sign word. Z3 is trusted for these checks. |
| [Compiled method checks](live/README.md) | 180,509 additions and 368,536 registrations across 1,887 fresh engines matched an independent reference. | The actual pinned method compiled into a separate harness. It compares the complete table after each append. |

The last two rows are independent evidence. The Coq proof does not take the SMT or test outputs as axioms. A proof from the actual implementation would still have to justify the link from machine expressions and vector operations to the transitions.

## 3. Public negative returns

The [observer](audit.py) selected the original paper’s 226 primary and 48 supplemental negative fallback records. It reconstructed the inputs and reran the pinned public methods, using Python and C++ certification on the existing routes. No certificate result was injected. Each checker backend accounted for 137 calls. The 274 calls share 48 panel, fixture and declared-count combinations. The replay starts a fresh solver per configuration, so its cold and warm distribution may differ from the original mixed panel.

| Build | Calls | Input rows | Rows sent for packing | Calls with splits |
| --- | ---: | ---: | ---: | ---: |
| Unified 64 | 80 | 3,904 | 3,904 | 16 |
| Unified 128 | 6 | 200,080 | 200,080 | 2 |
| Native Fast | 94 | 204,144 | 204,144 | 18 |
| Native Adapter | 94 | 204,144 | 202,610 | 2 |
| **Total** | **274** | **612,272** | **610,738** | **38** |

[Reference replay totals](evidence/summary.json) · [Individual calls](evidence/calls.csv)

All 274 replays observed a decline, matching forwarded arguments, the expected public opcode path, a zero foreign return code and an UNSAT answer without a key. The main node and split counts agreed with the published data. The optional adapter changed the formula in 30 calls. In the other 64 it returned the same signed clauses. A separate comparison reconstructed the representatives from signed binary consequences and checked the ordered rewritten rows. An early version of this comparison recorded an undirected edge in only one direction. Correcting the observer resolved that discrepancy. All reported rows come from the complete corrected replay.

The expected support and sign bytes were constructed from the signed literals and compared at the call, the following store and the following status read. Each snapshot contained 4,062,160 64-bit words in aggregate. Thirty-four calls used positions above bit 63. Six calls were cold and 268 warm. The largest input had 100,000 rows. These counters describe monitoring of the Python frames surrounding a native call. They do not expose native argument registers, intermediate writes, the complete C++ vector or a proof of `ExecutionBridge.solve`.

**Tuple controls.** The original negative panel used outer lists throughout. We repeated all 274 calls with outer tuples and enabled Unified’s trace option for all 86 Unified calls. In particular, the 94 Native Fast calls used the Python packing route for tuple input. Each tuple call produced the same checked packed buffer digest, return code, node count and split count as its list counterpart. The outer container and Unified trace option were the only differing columns. This is a paired stress check. It cannot isolate the effect of each factor in Unified. The extra calls reuse the original fixtures and do not increase the paper’s count of 9,438.

[Control totals](controls/summary.json) · [Control calls](controls/calls.csv)

The observer reads Python locals, logs the wrapper instruction offsets for comparison in memory and checks the row bytes around each foreign call. It records counts and digests in the CSV files. Monitoring may affect interpreter specialization. The results give evidence for the inspected calls under the recorded environment. A valid engine path in Coq has not been constructed from these logs.

## 4. What is still missing

A deployment-level theorem needs an independently justified semantics of actual calls, including input stability, loaded objects, successful foreign calls, memory and compiler effects. It must show that the selected build and rows agree with the model and construct a permitted engine rejection on those rows. Relevant operations include extraction, propagation, reduction, optional pair trials, repairs, state copies and returns through the search stack.

A precise next obligation is to connect an actual sequence of C++ vector appends and reads to the same evolving watch table. The reading step must use the table built from all input rows and all later additions. The present proof covers abstract construction. Replaying examples can catch discrepancies but cannot establish that obligation for all executions.

There is no new complexity bound or resolution of P versus NP.

## 5. Reproduction

Use the [verification instructions](REPLAY.md). The original package is included unchanged as a ZIP. The proof unit [Checked.v](Checked.v) concatenates the published Coq source and exactly two new files. The [checker log](verified.log) contains the previous 257 reports followed by 14 new closed dependency reports. The two new files add 16 theorems and one lemma. The explicit premises in their statements still apply.
