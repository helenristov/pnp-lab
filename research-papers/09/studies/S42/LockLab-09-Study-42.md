# LockLab · Paper 09 · Study 42
## Final proof audit for the SCC solvers

27 December 2026 · Path A · Working study pending independent review

**Decision.** Close this phase with a conditional theorem for Unified-SCC and Native-SCC. Of 20 original obligations, 15 have conditional support, four remain open and one exceeds Path A. None is closed across its full production scope. This is a count of broad obligations, not a measure of how much work is complete.

### What Paper 9 can claim

For the Study 32 sequential caller domain, assume faithful input capture, legal runtime calls, defined execution, correct route selection and the transition contracts of Studies 33–39. Assume each local operation finishes and each retry or split satisfies Study 41’s progress conditions. Then the modeled search terminates. A completed rejection excludes every model of the input if the rewrite and return contracts also hold.

For the private proof-required wrapper, assume sound evidence checks on the original captured input, mandatory validation and unchanged delivery. Every published SAT key then satisfies that input and every published UNSAT result excludes all satisfying assignments. A withheld answer makes no mathematical claim.

### Why the implications compose

Start with the original solution space. A valid rewrite preserves existence. Sound deductions retain compatible models. A repair must map any discarded solution to a retained one. A split covers both values and each saved sibling stays available until discharged. Thus a solution would leave a live alternative until success. Closing every alternative excludes a solution. The decreasing sum of Study 41 weights rules out an infinite sequence of modeled retries and splits. This argument does not bound the time polynomially.

A checked witness directly establishes existence. A checked refutation establishes impossibility by replay on the original rows. Neither argument recovers the producing execution. Study 32’s runtime assumptions R1–R7 supply service behavior only on legal calls. The program must establish those preconditions.

---
### Register I · Entry and search

Conditional means the cited evidence proves a restricted result or supports an implication with outstanding premises. Open means the central construction or totality claim is missing. Outside denotes an optional stronger scope. The original criteria are preserved in gaps.psv.

|ID|Grade|Evidence and remaining work|
|---|---|---|
|T1|Conditional|**Pin one production configuration** · 32–33 Reference build and selected mapped files recorded. Bind every resolved symbol, option, CPU requirement and cache selection to that configuration.|
|T2|Open|**Define real execution independently** · 32,38 Finite protocol independent of truth. Derive events for every real invocation, including faults, stuttering and infinite executions.|
|D1|Conditional|**Preserve the input value** · 04–06,33 Stable capture and snapshot argument. Derive identity and lifetime through all reads after the caller can mutate the original.|
|D2|Conditional|**Derive accepted_input** · 32–33 Domain guards and route model. Construct Paper 7 accepted_input from each real final decline and its parameters.|
|E1|Conditional|**Dispatch the intended problem** · 07,33 Capacity and readback lemmas. Prove every dispatch uses the right initialized buffer, engine and occurrence sequence. Exclude failed buffers.|
|E2|Conditional|**Supply Native rewrite evidence** · 33,40 Rewrite relation and reconstruction checks. Exhibit AdapterLink.Run for the actual transformed formula and its rejection. Direct paths bypass rewrite.|
|E3|Open|**Derive all reachable transitions** · 26–29,38 Abstract joint induction. Supply a simulation from all reachable source states including calls, exceptions and silent steps.|
|E4|Conditional|**Justify root and preprocessing failures** · 34–36 Startup rejection rules. Derive every root premise including the two generated Native probe origins.|
|E5|Conditional|**Preserve indexed clauses and watches** · 08,35–36 Propagation and watch checks. Preserve clause identity, indices, watches and rescheduling after every sort, growth and update.|
|E6|Conditional|**Justify equations and reduction** · 35–38 Reduction lemmas under scoped facts. Derive equation provenance at each use and revoke facts when leaving their scope.|
---
### Register II · Return, storage and public results

|ID|Grade|Evidence and remaining work|
|---|---|---|
|E7|Conditional|**Justify stops, repair and pruning** · 34–38 Pruning and repair rules. Produce actual stop, conflict or model transfer evidence for every removed alternative.|
|E8|Conditional|**Preserve branches and recursion** · 38–39 Pending sibling invariant. Prove fresh opposite probes, preserved frames and both required returns on every route.|
|E9|Conditional|**Connect status to API** · 31–32,40 Status guards and selected cleanup. Trace all statuses to a unique result or error without turning a failure into UNSAT.|
|E10|Open|**Complete the top-level implication** · 34,38,40 Abstract exclusion implication. Construct engine_case for real events, compose D2 and exact_obligations, then check excludes in Paper 7.|
|M1|Conditional|**Establish live ranges across instructions** · 12–18,27–31,39 Selected live ranges and saved frame rules. Derive legal access, alias separation, initialization and lifetime for every relevant read and write.|
|M2|Conditional|**Cover indirect effects and failure** · 19–31,39 Service and unwind contracts. Prove each call meets its ranges, ownership and failure conditions through cleanup.|
|W1|Conditional|**Cover checker answers** · 32,40–40B Certificate rules and replay tests. Verify both checker implementations and delegation or prove the mandatory independent gate for answer safety.|
|W2|Conditional|**Cover fallback SAT and public results** · 40–41 Witness checks and private length guard. Verify storage, expansion and unchanged publication of an exact original-formula key.|
|W3|Open|**Prove total correctness** · 41 Search rank under transition contracts. Prove whole-program progress, resource and decision delivery. Fixed-budget strict mode has a counterexample.|
|W4|Outside|**Match exact histories or remove trusted assumptions** · 32,39 Explicit runtime boundary. Exact histories and internal runtime proofs require a stronger theorem beyond Path A.|

---
### Scope and evidence

The reference is 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. The main target covers stable built-in inputs with 1–128 variables for Unified and 1–256 for Native, up to 100,000 normalized rows of width at most three. It includes Unified-64, Unified-128 and generated Native-256 direct and rewrite. Study 32 specifies the remaining caller and environment restrictions.

The audit compared the original Paper 9 and Study 32 register with the supplements through Study 41. It checked ZIP integrity for 43 archives including 40A and 40B, checked internal manifests for 30–41 including both patches, and matched 20 release and 23 private source identifiers. This does not authenticate every loaded binary. Earlier studies were reviewed through the paper and reports without rerunning every historical proof.

### Limits that affect publication

**Scope of learning.** Study 37 found that a learned equation failed for 72 of 432 original solutions while holding for all 288 retained solutions. Its valid scope matters. Study 31’s cleanup result covers selected Unified-64 paths. Study 30’s base 256-bit harness cannot replace checks on the generated Native engine.

**Version boundary.** The release lacks the private Unified key-length guard. Study 40 demonstrated excess length under injected output. The private default can still accept a bare fallback zero. Strict mode requires evidence. In the repeated 1,638 substitution tests the plain mode accepted 12 wrong answers from injected zeros. Both strict variants accepted zero wrong answers. These tests do not show an erroneous normal engine verdict.

**Totality.** The repeated Study 41 panel exhausted the default 100,000-record budget on all four routes. Reordering the same 37 clauses changed the proof from 1,769,471 records to 26. The longer proof replayed with a larger limit. This refutes guaranteed decision delivery for the tested strict configuration only. The release totality question remains open.

### Handoff

The audit reran Study 41’s 30 local symbolic checks and its four negative controls. The grades are review judgments. The audit script checks coverage and recorded evidence. No end-to-end proof assistant theorem is claimed.

If reopened, begin with T2 and E3 on the restricted Unified-64 startup path from Study 26. Construct the real execution relation, then connect D2 and E10 to Paper 7. W3 separately requires progress and delivery across every supported route. W4 stays outside the trusted boundary.
