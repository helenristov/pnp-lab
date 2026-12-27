# LockLab · Paper 09 · Study 38
## A joint invariant for search and saved branches

27 December 2026 · Path A · Working study pending independent review

**Finding.** A machine-checked induction step connects scoped deductions, repair, search and return in an abstract model with arbitrary finite stack depth. A negative answer is justified when the current state and every pending alternative have no solution. The proof is conditional on the transition contracts. Whether every execution of the deployed solvers meets them remains open.

### 1. What must survive a search step

Let E say that the captured formula has a solution. Let M say that the formula passed to the engine has one. These are truth values, independent of what the solver reports. Study 33 supplies the intended dispatch contract E = M. A rewrite may change the witnesses. We require only equal satisfiability at this boundary.

For engine assignment X, let m say X satisfies the engine formula. W(s) is the set of these assignments agreeing with the known bits of state s. Let C mean W(current) is nonempty. For pending alternatives numbered from 1 to d, let P[i] mean W(sibling i) is nonempty. Define A[0] = false and A[i] = A[i−1] OR P[i]. The central assertion is

    E = M = (C OR A[d]).

The pending list contains obligations to search a second child. It omits caller frames with no untried child. Its depth need not equal the machine call depth. A second assertion protects facts. If G is the context in which the live facts are justified, every active or pending state extends G. All facts hold throughout W(G). A learned fact may fail outside W(G), as Study 37 demonstrated.

The mask component represents each state by known bits K and true bits V. V is contained in K, K is contained in the used support, and the state retains each known bit of G with the same value. Agreement means ((X XOR V) AND K) = 0. These requirements apply to every live sibling, including those below the top.

### 2. Inductive argument and its assumptions

**Entry and deduction.** With no pending alternatives and an empty assignment, the engine witness set is the whole engine model set. Assume the initial facts are valid. A consequence true for each current witness may be imposed without losing one. This uses the conditional extension and reduction contract from Studies 35 and 36. A speculative request temporarily restricts the witness set. It must remain separate from a committed deduction.

**Learning and repair.** At root, the model permits narrowing G to the current state when adding a consequence. No earlier sibling may be pending. A repair has source and destination existence flags B and H. Given C = (B OR H) and a justified mapping B implies H, replacing the root by the destination preserves nonemptiness. The destination must extend the old state. The mapping can change the witness. The proof does not assume that every original assignment survives. Establishing the mapping for every actual successful repair remains a caller obligation.

**Split.** The two child witness sets must partition the parent by the decision bit. Push the unvisited child and select the other as current. The new prefix flag is A[d] OR R, where R denotes existence on the saved side. Since C = (L OR R), the central assertion is preserved. Earlier entries and inherited facts are unchanged. The argument is independent of child order.

**Resume and rejection.** A failed current child has C false under the local rejection contract. At positive depth the old A[d] equals P[d] OR A[d−1]. Loading the saved child and shortening the pending list therefore preserves the assertion. At depth zero, C false implies E false. Study 34’s local checks are needed to justify exclusion at the point of failure. This proof does not turn an arbitrary false C++ return into an exclusion.

### 3. What the machine checked

Z3 4.13.3 verified ten shared obligations and six additional obligations at each of 64, 128 and 256 bits. The 28 premise sets were satisfiable. Every negated conclusion was unsatisfiable. Five deliberately weakened checks admitted countermodels involving a lost sibling, invalid repair, leaked child fact, premature stop and changed dispatch truth value. The last is a simple check of the boundary assumption.

The SMT files use integer depth and arrays. For a free live index i the verifier assumes the invariant at i and at the old top and checks the new scalar and indexed assertions. Since the old invariant holds for every live index, these instances suffice. Entry establishes the base. Induction over finite sequences of these transitions gives the stated abstract safety result without a depth cutoff. The mask checks add canonical representations, containment and agreement for an arbitrary assignment. The existence flags summarize sets. The actual correspondence of those flags to concrete states, including the repair and split contracts, is external to the checker. The code generates verification conditions manually and trusts Z3.

### 4. Cross-check against instrumented engines

|Build|Runs|Splits|Resumes|Pending only|Peak depth|Checkpoints|
|---|---:|---:|---:|---:|---:|---:|
|Unified-64|16019|27|14|16|2|26191|
|Unified-128|16019|27|14|16|2|26191|
|Native-256|16016|32|10|16|3|27342|

Across 48,054 runs, 79,724 checkpoints passed. At 48 checkpoints only pending alternatives retained a solution. Counts include repeated observations and shared test formulas. The monitor also checked 394,058 extension calls, 34,928 reductions and 4,561 repair commitments. It reproduced Study 37’s nonglobal link in all three builds. No mismatch was observed.

The panel reuses Study 37’s combined-mode direct C calls and truth tables over fourteen positions. It compares the current and saved model sets, verifies a disjoint cover at splits, checks exclusion after false search returns, and tests existence before and after each successful repair. The monitor adds a separate pending list and passes child copies through a helper. This changes storage and execution. It cannot rule out corruption of the uninstrumented sibling. The deepest observed pending list had three entries.

### 5. Remaining production proof

**Next milestone.** Show that the actual continuation saved at the recursive disjunction preserves its child state, ownership, formula and fact context until the second call or short-circuit return. Start with Unified-64 and follow every effect of the first child, including logging, failure and cleanup. Then apply the same proof obligations to Unified-128 and generated Native-256.

The joint theorem also requires verified dispatch and rewrite, all legal accesses, clause and equation provenance, valid repair maps and accurate rejection events. The public checker, witness reconstruction, error handling, termination and final Paper 07 composition remain separate obligations. This study gives no universal running-time bound.

### Replay

Use Linux with Python 3, libz3.so.4 and g++ supporting C++17. Keep assertions enabled. The kit pins the Study 37 engine sources from release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. Generated instrumentation is temporary. Compare stdout and stderr with proof.log and trace.log.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB audit.py
