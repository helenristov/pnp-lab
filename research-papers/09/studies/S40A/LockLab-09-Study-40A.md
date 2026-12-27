# LockLab · Paper 09 · Study 40A
## Checking answers before publication

27 December 2026 · Private patch · Working study pending independent review

**Result.** Unified-SCC now rejects both overlong keys demonstrated in Study 40 in the patched build. Both solvers independently replay certified UNSAT evidence and validate SAT assignments at the public solve boundary. An optional proof requirement blocks unsupported fallback UNSAT results. The patch is local and has not been published.

### What changed

The shared Python module _evidence.py imports neither solver. Each wrapper retains an immutable tuple of captured rows before checking. It validates answers from both the certification and fallback routes. A SAT result requires a string of exactly n characters drawn from 0 and 1. Evaluation against each original row prevents a reconstructed key from being accepted merely because it satisfies a transformed formula. Keys are rejected rather than truncated.

For a certified negative result the verifier checks the original clauses, the optional binary base, the provenance of every base row, and a contradiction. It does not trust component identifiers, reported coverage statistics or the backend decision alone. The same checker can replay a JSON round trip against the original ordered formula. It runs in the same process as the solver, so the independence is algorithmic and assumes faithful execution and intact input.

### Why a partial binary base suffices

A copied row is checked against its original one-based index. A derived pair must be the common part of two triples whose remaining literals are opposites. Each original model must satisfy the pair, since the omitted literal cannot satisfy both parents. Every verified base clause is therefore necessary for the input. For UNSAT it suffices to show that this necessary subset is inconsistent. Proving the reverse implication is unnecessary.

An empty clause immediately proves a contradiction. Otherwise the verifier follows a path from a literal to its complement and another back. For current literal u, each referenced binary clause must contain its negation. If u holds, the other literal must hold. A unit is treated as a repeated literal. Induction over both paths rules out either truth value. Missing paths, invalid indices and invalid parents fail closed.

Eight Z3 obligations check the underlying logical steps and the conditional publication rule. Three weakened cases admit counterexamples. This is not a formal refinement of the Python verifier. For genuine producer output the additional work scales with the input and evidence size, plus the key length for SAT. Performance overhead has not been benchmarked.

### Fallback remains a separate decision

General search provides a status without a replayable proof. By default solve retains that behavior. Passing require_unsat_proof=True makes an unsupported negative answer raise ProofUnavailable. This exception means that a proof is missing. It provides no mathematical answer. A malformed certificate raises EvidenceError instead. Both are RuntimeError subclasses. A false checker UNSAT with no proof is rejected even in default mode.

The decision-only methods still omit evidence and are unchanged. The command-line interface has no new strict option. Applications requiring independent negative evidence should use the Python solve method with the keyword enabled.

### Verification record

|Check|Observed outcome|
|---|---|
|Normal solve calls|24,454 decisions unchanged|
|SAT assignments|18,924 checked against original clauses|
|Certified UNSAT answers|5,410 successfully replayed|
|Fallback UNSAT answers|120 oracle-checked without certificates|
|Injected Unified padding at n = 3 and 65|Both rejected|
|Corrupted certificates and wrong inputs|102 and 18 rejected|
|Deliberately invalid SAT responses|36 rejected|
|Proof-required fallback|6 genuine and 6 fabricated negatives withheld|
|Portable replay|18 JSON round trips passed|

The Study 40 truth-table panel covers both checker selections, Unified, Native direct and Native rewrite. Inputs repeat across routes. All 57 expected exceptions in the updated fault panel occurred. Four fabricated fallback zero statuses still passed in default mode, demonstrating the remaining trust dependency. These deliberate injections do not establish a naturally occurring wrong decision.

The existing snapshot suite passed 672 outer solve calls, 504 decision calls and 40 Fast packing or solve calls under input mutation. A clean patch application reproduced the tested wrapper and verifier files and passed the SCC checksum manifest.

### Use and replay

LockLab-40A.patch targets the Study 40 source snapshot at 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. It updates the SCC guide and manifest, adds the verifier and changes both SCC wrappers. The original engines remain untouched. To check the patch in a matching checkout, use git apply --check LockLab-40A.patch. The standalone kit already contains the patched source subset and needs no checkout to replay.

Use x86-64 Linux, CPython 3.12 with development headers, g++ and libz3.so.4. Run from the extracted kit. The examples in usage.md show both APIs.

    sha256sum -c SHA256SUMS
    python3 -IB test.py
    python3 -IB faults.py
    python3 -IB challenge.py
    python3 -IB proof.py
    bash snapshots.sh

### Remaining research before a universal claim

The main remaining evidence gap is a proof object for general fallback rejection. A future design must account for every branch exclusion and for repairs that preserve existence while changing the witness. A trace of learned facts alone does not justify dropping the other side. Study 41 has not begun.
