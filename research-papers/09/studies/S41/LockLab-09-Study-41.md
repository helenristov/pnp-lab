# LockLab · Paper 09 · Study 41
## Termination, checked answers and production execution

27 December 2026 · Path A · Working study pending independent review

**Finding.** Under explicit progress and evidence contracts, the search model terminates and the proof-required publication model cannot return a false decision. We found a supported input on which the private Study 40B configuration runs out of proof records. Even with ample machine resources, that configuration does not guarantee a decision. Universal refinement of the actual production programs remains open.

### 1. Three claims with different proof obligations

**Termination** means the computation ends, including by raising an exception. **Answer safety** means that any published SAT key satisfies the entry formula and any published UNSAT answer excludes every model. **Total decision correctness** additionally requires that every supported input receive an answer. An exception can satisfy the first two claims and violate the third.

We use Study 32’s sequential caller domain and trusted service contracts. The main domain is 1 to 128 variables for Unified and 1 to 256 for Native, at most 100,000 normalized clauses of width at most three. Exact built-in containers and integers, stable capture, ordinary options and correct bindings are assumed. R1–R6 specify service behavior on legal calls. R7 supplies adequate execution resources and eventual service completion. A configured proof limit remains part of the program. More memory cannot change its value.

The baseline is release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. Studies 40A and 40B are private wrapper changes. Proof-required calls in this report refer to that patched snapshot. The progress panel uses the unchanged fallback sources with additional monitoring. The claims do not extend to concurrent calls or arbitrary runtime changes.

### 2. A decreasing measure for search

Let u count used variables still unassigned. Let k be the smaller of 256 and the number of active equations. A local retry decreases the following nonnegative integer.

    L(u,k) = 257u + 256 − k

A failed probe with one survivor, a common deduction or a successful repair commits at least one fresh variable. Even a full reset of k cannot offset that decrease. A retry that changes no assignment must be the root learning path. Its guard requires fewer than 256 equations and its changed flag requires at least one insertion. Thus clipped k increases. A single batch may overshoot 256. Clipping still gives strict progress.

A call can create two children. To count both the active state and all unvisited siblings, define H(0) = 1, H(u) = 2H(u−1) + 1. Assign each open state the following weight and sum over the pending search.

    W(u,k) = 257 H(u) − k
    H(u) = 2^(u+1) − 1

Each child has at most u−1 free variables. Their combined weight is at most 514 H(u−1). Even at k = 256 the parent weighs at least one more. A retry with fewer free variables decreases the weight, as does adding an equation without changing u. A conflict removes a positive term. Resuming a saved sibling uses the term already included. Success can stop immediately. Only unvisited alternatives count. Administrative returns must finish in finite time.

The measure proves absence of infinite modeled search under those contracts. It is a mathematical integer, not a machine counter, a runtime prediction or a polynomial bound. The implementation must still establish the premises on every reachable transition.

### 3. Progress within a search step

**Propagation and elimination.** For a queue of pending variables, use the count of unknown bits plus the pending count. Removing one pending bit costs one. Each newly forced bit transfers one from unknown to pending. The sum therefore falls by one. A further outer algebra round requires fresh bits. Eliminating a row with the same highest bit strictly decreases the unsigned residual mask. Back substitution and set scans clear bits of finite masks.

**Graph and helper work.** The first SCC traversal consumes an unscanned edge or pops a vertex. Its measure is remaining edges plus unseen vertices plus stack size. Discovering a vertex moves one unseen vertex onto the stack. For the reverse traversal use twice the undiscovered count plus stack size. Path reconstruction follows discovery parents. Repair guard recursion and speculative refutation decrease their respective remaining depths. Native preprocessing has at most eight passes and an insertion budget of 4,096. It also uses finite mask scans. These arguments require valid arrays, counters, progress of iterators and correct marking on discovery.

**Writer and verifier.** Every continuing iteration of the Study 40B writer appends a record. A positive finite limit bounds this loop, with an exception when no more records can be emitted. Each replay scans finite evidence. Ignoring the configured limit, a unit node has one smaller child, a split has two and a close has none. With n variables this gives at most H(n) tree records plus at most 32 prefix records in this writer. This loose bound assumes fresh decisions, correct rows and finite helper work. It does not guarantee a feasible allocation.

### 4. What a verified public answer means

In the proof-required model, the trust obligation moves to evidence checking. If the key has exact length, binary characters and passes all original rows, it witnesses satisfiability. For certified UNSAT, replay justified short clauses and a contradictory pair of paths or an empty row. For fallback UNSAT, replay every proof record against the captured formula using Study 40B’s scope and repair rules. If these checkers are sound and their results reach the caller unchanged, producer truthfulness is unnecessary for answer safety.

For ordinary fallback without a proof, the argument instead requires the actual captured formula and engine input to agree in satisfiability. The Study 38 invariant must hold and every negative return must exclude the active branch and all pending siblings. Only then does status zero justify publishing UNSAT. Study 39’s memory contracts and the exact Paper 07 execution bridge are still required. Study 32’s trusted runtime alone does not supply these facts.

### 5. Counterexample to guaranteed proof delivery

The example has 39 active variables and 37 clauses. Begin with 17 independent positive pairs (1 OR 2) through (33 OR 34). On variables 35 through 39, include each of the ten triples once all positive and once all negative. Among five Boolean values three are equal, so a triple always fails. The pairs cannot restore satisfiability.

All four routes returned ordinary UNSAT. Requiring proof without a writer withheld the verdict. With generation enabled, the default 100,000-step budget raised ProofUnavailable. Placing the same twenty contradictory-core clauses first produced a verified 26-record proof on all routes. A limit of 26 succeeded and 25 failed. Unified-128 used 65 declared variables to select its wide engine, leaving the extra positions unused.

The writer first repairs one pure literal. With pairs first, 16 independent pairs remain. At each pair it branches on one literal and on the negative side forces the other. Each internal pair node costs two records. The core costs 25 records per leaf. Thus the predicted count is 1 + 2 × (65,536 − 1) + 25 × 65,536 = 1,769,471. The standalone writer generated and replayed exactly that many records with the larger limit. This is a property of the current writer and clause order. It is not a lower bound on proof size for the formula.

### 6. Verification record

|Build|Runs|Retries|No new assignment|Queue steps|
|---|---:|---:|---:|---:|
|Unified-64|16019|10495|230|261112|
|Unified-128|16019|10495|230|261112|
|Native-256|16016|11655|270|257860|

The instrumented panel checked progress and model preservation in 48,054 runs. Of 32,645 retries, 730 needed the equation component of the measure. No monitored progress assertion failed. The maximum observed pending depth was three. These observations are bounded and use temporary instrumentation.

The public wrapper experiment used deliberately substituted outputs, including false engine statuses. Each mode had 546 cases across both solvers and the rewrite option.

|Mode|Correct answers|Wrong answers|Withheld|
|---|---:|---:|---:|
|Plain patched solve|87|12|447|
|Require proof only|78|0|468|
|Require and generate proof|105|0|441|

All 12 wrong answers used an injected fallback zero on a satisfiable input. They do not show that the original engines generated a false UNSAT. Withheld counts include both simulated errors and evidence failures. The study is not estimating error rates.

Z3 checked 30 local implications with satisfiable premises, including progress ranks, bit operations and answer composition. Four weakened cases had countermodels. A separate integer check covered the height recurrence for 0 through 256 free variables. The code does not translate entire functions into a proof assistant. The inductions above are written arguments using those local results.

### 7. What remains for Paper 9

A defensible paper can report the conditional termination argument, the checked-answer guarantee under verifier assumptions and the finite-budget counterexample. A universal production theorem would additionally require deriving all transition and memory contracts from actual executions, proving the verifier implementations and caller bindings correct, and connecting exceptions and normal outcomes to Paper 07. Total decision coverage would also require a proof-delivery policy that cannot withhold a supported decision under its stated resources.

### Replay

Use x86-64 Linux, CPython 3.12 with development headers, g++ with C++17 and libz3.so.4. Keep assertions enabled. The large proof replay uses additional memory. Commands run in the extracted kit. The source snapshots are unchanged.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB routes.py
    python3 -IB panel.py
    python3 -IB order.py
    (cd engine && python3 -IB audit.py)
