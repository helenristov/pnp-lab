# LockLab · Paper 09 · Study 36
## What must hold on entry to extend and reduce?

27 December 2026 · Path A · Working study pending independent review

**Finding.** All 41 direct call sites in the pinned fallback sources were exercised with a compatible witness at least once. All 427,081 observed entries passed the checks below. Eleven local implications were checked symbolically. The universal claim remains open because the checker observes executions and the local implications do not establish an invariant over every reachable C++ state.

### Entry contract

Let F be the original formula dispatched to the engine. Let W(s) be its models that agree with the known bits K of the incoming state V. Require V AND NOT K = 0, K within used, legal masks, live storage and valid references. An inconsistent branch may have empty W(s). The caller's proposed values are meaningful only on the request mask, and an inconsistent request may correctly be rejected. For reduce require fresh zeroed output state. Candidate is written on the success path.

Every stored clause and equation must hold on W(s). Each watch must be an authentic occurrence at index 2i plus the forbidden bit. A stronger sufficient condition is global entailment by F. It is unsafe to assume that a fact proved after a repair holds for every original model. Use a retained root context R instead. Require W(s) contained in W(R) for each consumer of a fact learned under R.

### Source argument and limits

The target is release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1 with Study 33's generated matched Native source. audit.py pins both C++ hashes and enumerates the direct invocations, counting the two calls on Native line 456 separately. sites.csv records each line, argument expression and observed counts. Unified uses the same source twice. Each Unified build has ten extend and two reduce sites. Native has fifteen extend and two reduce sites.

1. **Initialization and copies.** State members default to zero. Both reduction callers declare fresh local units objects. The initial singleton write adds the support before setting the complementary value. Copies preserve the canonical predicate. Merging masked values into the known set preserves it bit by bit. Study 35 supplies the conditional propagation argument. Full source semantics must still establish copy and storage fidelity on every edge.
2. **Clause origin.** Start from the admitted packed rows. In add, visiting each support bit appends the clause to its forbidden-value list. Two forbidden triple patterns that agree except at the removed variable exclude their common projection, since either value would complete a forbidden word. The Native pair pass adds a clause only after exactly one inner trial succeeds. The forbidden y bit equals the zero-trial success flag. A witness with the corresponding x value cannot choose that failed side, assuming sound extension. Earlier retained root commitments must remain in scope.
3. **Equation origin.** Four forbidden even words force odd parity and conversely. Opposite binary forbidden words impose a signed link. The two-probe learning path is guarded by root. If the probes entail different values a and b for bit x under t=0 and t=1, then x XOR t equals a. If they agree the value is common. These arguments require sound probes from the same parent and preservation of their results. A stored link may depend on the root commitments active when learned.
4. **Scope.** Narrowing preserves earlier entailments. A fact established at a shared parent applies to both children. A fact proved only in a child generally cannot be reused in its sibling. The SMT control admits a model outside the establishing context that violates the conclusion. To close the induction, show every consumer retains the relevant commitments, including retries, repair probes, failed extensions and pending continuations. An existence-preserving repair alone does not show that arbitrary learned facts remain in scope.

These are mutually dependent invariants. A proof can induct over chronological transitions. Start with validated rows and empty stores, apply Study 35 with the current invariant, then use its conclusions to justify each newly admitted fact. Establish the preserved context before the next call. This argument assumes exact execution of the described operations. It has not been mechanized over the complete program.

### Observed entries

|Build|Sites|Calls|With a compatible model|With equations|
|---|---:|---:|---:|---:|
|Unified-64|12|142291|103732|23961|
|Unified-128|12|142291|103732|23961|
|Native-256|17|142499|103796|25227|
|Total|41|427081|311260|73149|

The combined-mode C entry harness compares the original clause prefix against the source rows, rebuilds the expected ordered watch occurrences, checks the used mask and support, and compares each added clause and equation with a truth table over up to 12 active variables. It checks state before applying each request. The two reduction outputs for units are checked for zero initialization on entry. No stored fact failed even the stronger global comparison in this sample. This does not license removing the scope requirement.

The Study 35 baseline covered 426,830 entries but all five Native pair-pass sites had empty witness sets. Three additional satisfiable formulas per build raised the panel to 48,030 engine runs. The five sites now have 42, 1, 77, 77 and 1 nonempty entries respectively. The two opposite-setting retries have particularly limited coverage. Baseline and expanded totals overlap. The baseline is archived in baseline.csv. To recreate it, omit the three run statements immediately before the random generator in panel.hpp and direct audit output to a separate file.

A separate harness calls the unmodified extract routine with each of 16 binary and 256 ternary forbidden-pattern subsets on one support each, in a fixed order. All resulting clauses and equations held for 1,056 group/witness combinations per build. Duplicate rows, arbitrary layouts and interacting groups remain outside that exhaustive domain.

### What remains

The 11 Z3 implications concern value and support preservation, local reasoning, indexing and scope. Their premises were checked for consistency. The harness and symbolic checks share the trusted bit helpers in parts of the comparisons. They do not prove C++ lifetimes, non-aliasing, exception paths, machine-level correspondence, arbitrary inputs, Python dispatch or certification. A concrete next proof target is the joint invariant for root commitments and fact creation at Native line 463 and the root link insertions at Unified line 355 and Native line 386. Prove that every later consumer inherits the establishing context. E3, E5, E6, E8 and E10 remain open at production scope.

### Replay

Use Linux, g++ with C++17, Python 3 and libz3.so.4 with assertions enabled. Run in the extracted directory. The instrumentation is generated in temporary files. The release sources are unchanged.

```sh
sha256sum -c SHA256SUMS
bash extract.sh
python3 -IB audit.py
python3 -IB prove.py
```

Compare against extract.log, sites.csv and proof.log. The audit regenerates sites.csv. The SMT files are included for inspection.
