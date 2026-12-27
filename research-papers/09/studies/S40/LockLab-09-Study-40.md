# LockLab · Paper 09 · Study 40
## Can the public solver answers be trusted?

27 December 2026 · Path A · Working study pending independent review

**Verdict.** The conditional proof connects certificate evidence, fallback search, reconstruction and error handling to the public answer. Every normal answer tested agreed with independent truth tables. A universal proof for the Python and C++ implementations remains open. In particular, the public wrapper trusts a reported UNSAT decision from the checker or a zero status from the engine.

### 1. What a public answer promises

Fix the original captured formula F and its declared number n of Boolean variables. A successful solve call returning SAT must provide exactly n binary characters in variable order satisfying F. UNSAT requires that F have no model. A decision-only method promises the same truth value without returning a key. An error must not turn into a mathematical verdict. These are safety properties. They do not require an operation to terminate or guarantee available memory.

Study 40 addresses the E9, W1 and W2 obligations from Study 32 on the pinned Python interfaces. It assumes stable admitted input, correct bindings, defined execution and valid service calls. It uses the conditional dispatch, search and storage results of Studies 33–39. Neither the command-line parser nor concurrent execution is included.

### 2. Certificate route

**Binary formulas.** An empty row excludes every assignment. Otherwise each row (x OR y) entails the edges from NOT x to y and NOT y to x. A unit is the same literal twice. Truth propagates along a path by induction on its length. If the reported paths lead from a literal to its complement and back, both possible values contradict an edge. The evidence can be replayed without trusting component numbers.

When the graph has no contradictory component, consider a genuine source-to-sink numbering. Set a literal true when its component follows its complement. For an edge u to v, the reverse complement edge goes from NOT v to NOT u. If u is true, the two edge inequalities force v true. Every clause then holds. This requires correct graph construction, complement pairing and a valid numbering. The symbolic check verifies the ordering implication. It does not certify the implementations of both graph traversals.

**Coverage of triples.** Build a binary base B from copied short rows and pairs of triples differing only on the omitted literal. At least one parent forces the retained pair for either setting of that literal. Thus F implies B. An inconsistency of B suffices for UNSAT even when triples remain uncovered. For SAT, each triple either contains a retained pair or is implied by B because its simultaneous negation contradicts B. A satisfiable negation test declines certification. It cannot prove F unsatisfiable.

The C++ checker can delegate via NotImplemented to Python. In particular pure binary cases delegate. A final None routes solve to fallback after validation, while decide_certified raises on a decline. The tests distinguish these outcomes. They exercise the instance methods and the pure binary decision helper.

### 3. Fallback, reconstruction and failures

For the direct routes, packing must represent the captured rows. Under Native rewrite, let G be the transformed formula. A consistent signed representative relation substitutes a representative bit XOR a sign flag for each variable. Substitution preserves the literal’s truth and tautological clauses can be removed. Incompatible signed paths imply a contradiction if every link was justified. An UNSAT result on G transfers to F when each original solution projects to G. SAT transfers by expanding the actual witness and checking the original clauses.

The Study 38 search invariant rules out a model when the current branch and every saved alternative have been excluded. Study 39 describes the required storage conditions. Deriving those exclusions from every concrete status zero is still necessary. No independent fallback UNSAT proof object is returned by the tested interfaces.

The checker in prove.py parses the three Python fallback functions. It extracts the integer status guard and checks the subsequent SAT and UNSAT selection. For a normal call, zero selects UNSAT, one selects SAT and any other integer reaches a RuntimeError guard. Packed word checks cover all bit positions at the three engine widths. Under zero padding, reversing a zero-padded binary rendering puts variable i at character i − 1. Native expansion must apply the signed representative before publishing the key.

### 4. Measured results

|Route|SAT keys|UNSAT answers|Total solve calls|Disagreements|
|---|---:|---:|---:|---:|
|Binary SCC|6072|4100|10172|0|
|Direct coverage|4728|302|5030|0|
|Implication category|2104|1008|3112|0|
|Fallback|6020|120|6140|0|
|Total|18924|5530|24454|0|

The implication category includes inconsistent binary bases with pending triples. Those UNSAT decisions do not require a separate implication test. Counts combine repeated inputs across Unified, Native direct and Native rewrite with Python and C++ backend selection. They are calls, not distinct formulas. Decision-only comparisons are separate from the solve total.

For every SAT answer the oracle checked key length, alphabet and each original clause. For 5,410 certified UNSAT answers it replayed 3,678 empty-clause certificates and 1,732 complementary path pairs containing 4,872 edges. Across all certified answers it checked 5,408 derived binary rows against their two original parents. The 120 fallback UNSAT answers were checked by exhaustive evaluation. Native rewrite reported merges in 80 SAT and 32 UNSAT calls.

The panel covers every subset of the normalized clause universe for one and two variables, every subset of at most three clauses for three variables, and every subset of the eight strict triples on three variables. It adds zero-variable cases and directed tests at widths 6, 64, 65, 128, 129, 192, 193 and 256 where supported. The oracle enumerates only variables occurring in the formula. Large declared widths test indexing with few active variables. These experiments do not exhaust arbitrary large inputs.

### 5. What the fault tests revealed

**Expected errors.** Fifty-two deliberately triggered errors raised exceptions. Cases include invalid input, unsupported fallback sizes, unavailable required backend, packing failure, invalid engine codes, failed or corrupted witness reconstruction and injected memory errors. Additional controls checked automatic backend selection and explicit delegation. These tests do not cover all exception sites or every allocation in the checker.

**Trusted negative answers.** Replacing the engine return with zero on a satisfiable triple caused a false public UNSAT in four configurations. Replacing the checker result with a fabricated UNSAT dictionary did so in three configurations. These probes deliberately violated the producer contracts. No unmodified producer was observed returning those false answers.

**Key length.** With a fabricated valid low bit and an extra high bit, Unified returned four characters for n = 3 and 66 for n = 65. The original clauses were satisfied, but the key length contract failed. The format width is a minimum. Native direct rejected the malformed key. Native rewrite expanded exactly n bits and the result satisfied F. No normal run exhibited excess padding. A defensive improvement would be an explicit length and alphabet check on Unified’s returned key. No solver was modified.

### 6. Proof status and replay

Z3 checked 32 obligations with satisfiable premises and unsatisfiable negated conclusions. They include local certificate and rewrite logic, source-linked status checks, report bit extraction and a conditional publication rule. The publication rule assumes the checker and fallback contracts. The proof therefore cannot establish their correctness independently.

The next integration step is to derive valid evidence from every actual checker return, link status zero to a verified search rejection and show exact reconstruction and safe error propagation on every reachable path. An independent certificate validator could reduce reliance on checker internals for solve. Decision-only and fallback UNSAT would still need their own evidence or proofs.

The kit contains 20 pinned source files from release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. Use x86-64 Linux, CPython 3.12 with development headers, g++ supporting C++17 and libz3.so.4. Run from the extracted directory with assertions enabled. The test harness builds in temporary directories. Compare against proof.log, test.log, counts.json and faults.log.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB test.py
    python3 -IB faults.py
