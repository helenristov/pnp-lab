# LockLab · Paper 09 · Study 37
## When a learned equation depends on repair

27 December 2026 · Path A · Working study pending independent review

**Finding.** Unified-64, Unified-128 and generated Native-256 all learned an equation that fails on 72 of the original formula’s 432 solutions. Every one of the 288 solutions retained by the repair satisfies it. This refutes the stronger claim that every learned equation holds globally. The experiment found no improper use of the equation. A universal proof for all production executions remains open.

### 1. Reproducible example

Use eleven variables. A negative index denotes negation and a tuple denotes a disjunction. Include the following two clauses once.

    (-1, 2, -3)    (-1, -2, 3)

Include each of these eight clauses three times. Multiplicity affects the solver’s ranking, while the set of solutions stays the same.

    (1, 2, 4)    (1, -2, -4)    (1, 3, 5)     (1, -3, -5)
    (6, 7, 8)    (-6, -7, -8)   (9, 10, 11)   (-9, -10, -11)

Each of the last two triples has six nonmonochromatic assignments. When x1 = 1 the first two clauses force x2 = x3. Variables x4 and x5 are free. This gives 2 × 4 × 36 = 288 solutions. When x1 = 0, x4 is the complement of x2 and x5 is the complement of x3. This gives 4 × 36 = 144 solutions. Exactly half of these 144 violate the learned equation. For example, 00110100100 in index order has x2 different from x3. To map any discarded solution to a retained one, set x1 to one and copy x2 into x3. This explicit map proves existence preservation for this instance.

The combined-mode trace on each build reports guarded repair committing x1 = 1, then learning x2 XOR x3 = 0. The program finds a verified key. Study 36 observed only globally valid facts in its sample. The new example explains why that observation cannot become a general proof premise.

### 2. Conditional scope theorem

Write W(s) for the original formula’s models agreeing with state s. Say b extends a when b retains every bit fixed by a with the same value. Then W(b) is contained in W(a). A fact established at a remains true at any such b. This statement requires no claim that every original solution survives a repair.

**Assumptions.** Use Study 32’s sequential runtime boundary. Assume faithful storage and copying, valid initial clauses, sound propagation under Study 35’s preconditions, and the actual control and data dependencies described below. The theorem concerns the validity of stored facts, not whether every pruning or repair operation is complete.

**Creation.** Extraction resolves two forbidden patterns differing in one bit and recognizes forbidden parity classes. For Native pair learning, one inner setting is impossible. Its forbidden pair is valid because earlier preprocessing commitments follow from exclusion of the opposite settings. This precedes repair. For root learning, let t be the probed bit. If both trials force x, with opposite values a and b, then x XOR t equals a for every witness at the root. Equal values instead give a common deduction. The root guard prevents insertion from an internal search node.

**Preservation.** Induct over finite sequences of events. At insertion, older facts remain valid by containment and the new fact holds by its derivation. Ordinary extension adds bits without changing existing ones. Both repair probes start from copies of the current state. A successful repair installs the destination, which extends that state. Guarded subcalls retain the inherited commitments. A repair can change the witness, but the retained state still extends the scope of every earlier fact.

**Branches and returns.** Both saved children extend the same parent. Internal descent cannot add root links. Provided the saved sibling and the shared facts are preserved, the second child inherits the parent’s facts even when the first child fails. A child-only deduction would require an independent justification before reuse. Deletion of an equation removes the corresponding use obligation. The combined-mode panel does not exercise restart clearing.

This proves scope preservation in the stated transition model. The induction is a written proof. The machine checks cover local implications and observations of instrumented code. They do not derive every transition from C++ or machine semantics.

### 3. Mechanical verification

Twelve Z3 checks confirmed the local implications with satisfiable premises. Three deliberately weakened models allowed counterexamples involving a changed fact, a lost commitment or a child-only deduction. The checks are manually translated Boolean obligations.

|Build|Runs|State checks|Root links|Repairs|Sibling entries|With equations|
|---|---:|---:|---:|---:|---:|---:|
|Unified-64|16019|202908|261|1520|14|7|
|Unified-128|16019|202908|261|1520|14|7|
|Native-256|16016|204407|307|1521|10|5|

The 48,054 engine runs produced 610,223 state checks, 829 root links and 4,561 successful repair commitments. Native inserted one pair through the preprocessing pass. All 38 second-child entries passed, including 19 with equations present. Those 19 include added independent binary equivalences. They do not demonstrate that the repair-dependent link from Section 1 reached a second child. The count of three nonglobal link events represents one example repeated on three builds.

The monitor records a context and copies the fact stores after extraction, each Native pair and each root link. At insertion it checks the new context extends the preceding one, all added clauses hold globally in the panel, and every stored equation holds for the retained models. At selected routine entries, repair commits and sibling transitions it checks context containment and store equality. The truth tables use fourteen positions. Counts in the eleven-variable example divide out eight assignments to three unused positions. Random cases use seed 3409. Cases reaching siblings are replayed with an independent two-variable equality, so totals differ by build.

### 4. Remaining roadmap

**Reachable executions.** Mechanize the joint invariant over initialization, clauses, watches, equations, repair, branching and storage. Derive each call precondition and prove every discarded side is impossible or has a valid repair. Include failure, cleanup and resumption. Study 37’s sampled checks do not cover every intermediate write.

**Public results.** Prove both certification implementations, delegation, error handling, status propagation, SAT witness reconstruction and verification against the original formula. The work originally planned under Studies 35 and 36 in Study 32 remains open. Those numbers were used for propagation and entry checks.

**Composition.** Derive Paper 07’s accepted_input and engine_case from actual declined UNSAT runs. Prove progress and termination under the explicit resource assumptions for total correctness. Separate any stronger claims about runtime internals or exact execution histories. This roadmap gives proof obligations, not a fixed number of remaining studies.

### 5. Replay

The kit contains the Study 36 source snapshots for release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. Unified uses the default and WIDE builds. Native uses the generated matched source. Use Linux, Python 3, libz3.so.4 and g++ with C++17. Keep assertions enabled.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB audit.py

Compare the results with proof.log and trace.log. The original solver files remain unchanged. Temporary instrumentation checks the combined-mode C entry route. Python dispatch, certification and deployed binary identity are outside the experiment.
