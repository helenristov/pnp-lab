# LockLab · Paper 09 · Study 40B
## Independent proofs for fallback UNSAT

27 December 2026 · Private prototype · Working study pending independent review

**Finding.** All 120 fallback UNSAT calls in the Study 40 regression panel produced independently replayable refutations. The verifier starts from the original clauses and requires evidence for each deduction, repair and branch closure. The proof certifies the verdict. It does not establish that the C++ engine followed those exact steps or that every future run can produce a certificate within a fixed budget.

### 1. The trust boundary

The Study 40A wrappers already replay binary certificates and validate SAT keys. In the new opt-in path, after the fallback reports UNSAT a separate Python writer constructs a refutation against the frozen original input. It does this even when Native used a signed rewrite. It never uses the engine's zero status as a proof step. The result is returned only after successful replay. The checker imports neither engine, the writer, nor a SAT library. It needs only standard Python.

The evidence is a flat JSON sequence with one-based clause references. Replay checks the supplied input. A caller receiving a file from elsewhere must compare its input with the intended formula or pass trusted rows directly to verify. This is a LockLab-specific format. It is not a standard LRAT or DRAT certificate.

### 2. Five rules and the safety argument

**Unit.** A cited clause has no true literal and exactly one remaining literal. Every compatible model must satisfy that literal. The verifier fixes its value.

**Split.** An unassigned literal selects the first child. The verifier saves the opposite assignment together with the current clause count. Together the two children cover the parent. Proof steps cannot choose to skip the second child.

**Close.** A cited clause must be false in the current state. The verifier discards this branch, restores the last pending sibling and truncates the clause store to the saved count. With no pending sibling the proof is complete. An unfinished stack, missing final conflict or trailing step causes rejection.

**XOR.** A learned signed equality a = b represents two binary clauses, (−a OR b) and (a OR −b). For each, assume its negation and replay the referenced unit steps through a final false clause. This is reverse unit propagation. Neither new clause is installed until both checks succeed. This rule supports two-variable links. Higher-arity elimination steps can be bypassed by a separate refutation of the original clauses.

**Repair.** The writer proposes a target literal and simultaneous assignments to uncommitted variables. Each assigned bit may be a constant, an input bit or its complement. A copied bit acts as a guard. For a putative model on the discarded side, substitute the proposed outputs in every changed clause. The resulting clause must be true under the source assumptions, tautological, or contain the unresolved part of a cited existing clause. Unchanged clauses stay true. The checker requires the target to be fixed to the retained value. This proves that a discarded model would map to a retained model.

### 3. Why a completed proof excludes every model

At entry the current state is empty and there are no siblings. Assume the formula has a model. At each step some active or pending branch must have a compatible model satisfying its scoped clauses. Unit and XOR steps preserve witnesses. A repair can replace the witness and must preserve all established commitments and clauses. A split sends the witness to one of two children. A closed child has no witness. Restoring the sibling removes facts learned only in the closed subtree. By induction, closing the final branch contradicts the initial assumption.

This is a written induction over the format. Thirteen symbolic checks cover its local Boolean rules. The Python parser, state transitions and implementation of the verifier have not been formally verified. The writer may omit optimizations. A complete binary split tree with a falsified input clause at every leaf is sufficient for any finite normalized UNSAT input in the supported widths. It can be exponentially large.

### 4. A worked example

The bundled example has 12 active variables and 28 clauses. A guarded component based on Study 37 is combined with seven triples on variables 6 through 12, each constrained to have both colors. Independent enumeration of 4,096 assignments confirms UNSAT. The components are disjoint, so this is a mechanism test. The repair is not necessary to refute the second component.

Both engines reported a guarded repair and a learned link. The proof sets x1 to one and copies the input x2 into x3. It then proves x2 = x3 under that commitment using original rows 2 and 1. The first branch sets x2 false and cites learned row 30 to force x3 false. The full certificate has 91 records.

|Rule|Records|
|---|---:|
|Repair|1|
|Signed XOR link|1|
|Binary split|15|
|Unit deduction|58|
|Branch closure|16|

The engines reported zero recursive splits for this example. The independent proof uses 15. The difference illustrates why verdict correctness and exact execution correspondence are separate claims.

### 5. Test results and remaining limits

The Study 40 panel ran 24,454 solve calls across checker choices and solver routes. All 18,924 SAT keys, 5,410 certified UNSAT decisions and 120 fallback UNSAT decisions agreed with independent evaluation. All 120 fallback proofs passed JSON round-trip replay. Counts reuse inputs across configurations.

Eight configurations ran the guarded fixture. All 64 deliberately damaged certificates were rejected. Eight tiny budgets, eight proof-required calls without generation and eight fabricated fallback zero results on a satisfiable input were withheld. Separate controls rejected a sibling leak, a missing branch, an unsafe repair and an overwrite of an existing commitment. Two positive controls checked chained implications and a nontrivial repair reason.

Four additional formulas from the Study 39 workload ran across four routes. All 16 proofs replayed. The engines themselves split on eight runs, including both Unified widths and both Native routes. The independent proofs used four to nine splits each.

**Limits.** Generation is optional and can repeat substantial search. The default limit is 100,000 records. It is not a bound on time, bytes or memory. The automatic writer proposes a restricted repair and signed links near the root. The verifier supports a wider set of substitutions and scoped links. Arbitrary guarded repair trees and higher-arity XOR row histories are not directly serialized. The fallback proof does not replace the outstanding production refinement or termination proofs. Study 41 has not begun.

### Use and replay

The cumulative patch includes Study 40A and targets the pinned snapshot 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. Apply it to that clean base only. The kit contains the patched source subset. See usage.md for the Python API. With prove_fallback=True and require_unsat_proof=True the caller gets a validated answer or an exception. ProofUnavailable supplies no verdict. Defaults and decision-only APIs remain unchanged.

Run the first command from the extracted kit to check the example without building a solver. Full replay uses x86-64 Linux, CPython 3.12 with development headers, g++ with C++17 and libz3.so.4.

    python3 -IS source/solvers/scc/fallback_verify.py example.json
    sha256sum -c SHA256SUMS
    python3 -IB controls.py
    python3 -IB logic.py
    python3 -IB test.py
    python3 -IB challenge.py
    python3 -IB recursion.py
