# LockLab · Paper 09 · Study 34
## When can a fallback engine soundly return false?

27 December 2026 · Path A · Working study pending independent review

**Finding.** All 32 inventory entries have valid conditional rejection rules. They share 12 logical patterns. Mechanical checks cover the local implications. Establishing their premises at every reachable C++ execution remains open. In particular, a failed call to extend is evidence of impossibility only if its clause and equation reasoning is sound in the current scope.

### Scope and observations

The target is [release 222b00f](https://github.com/helenristov/pnp-lab/tree/222b00ff18b47cd07c0dc854ee6000e4b4829fc1) under the sequential runtime assumptions in Study 32. The kit checks SHA-256 against the Paper 09 audit ledger for both Unified builds and the Study 33 matched Native source including pair probing. The harness verifies source lines and the set of explicit false and recursive disjunction sites in search/body and solve. The audit distinguishes 29 explicit returns and three disjunctions from four relays, three C status conversions and twelve errors. Source identities do not identify the running instrumented binaries with deployed images.

Each cell gives source line / observed false events. A dash means that the code is absent. Zero means the experiment did not observe the event.

|Rule|Unified-64|Unified-128|Native-256|Reason for rejection|
|---|---:|---:|---:|---|
|S1|382 / 1|382 / 1|413 / 1|Empty clause|
|S2|385 / 1|385 / 1|416 / 1|Opposing units|
|S3|393 / 23|393 / 23|424 / 23|Inconsistent parity|
|S4|404 / 18|404 / 18|435 / 18|Initial propagation conflict|
|N1|—|—|448 / 1|Both settings fail|
|N2|—|—|458 / 1|Both inner trials and opposite outer setting fail|
|B1|314 / 0|314 / 0|345 / 0|Complete assignment fails|
|B2|316 / 0|316 / 0|347 / 0|Failed candidate and empty ranking|
|B3|331 / 6169|331 / 6169|362 / 6165|Both probes fail|
|B4|344 / 0|344 / 0|375 / 0|Conflict after common deductions|
|B5|361 / 0|361 / 0|392 / 0|Conflict after learning XOR links|
|B6|373 / 3|373 / 3|404 / 2|Both recursive calls fail|

### Conditional theorem and proof

Fix the formula F supplied to an engine. A witness is an assignment X satisfying F and agreeing with values V on known bits K. At a current state let m indicate the existence of such a witness, selecting one when it exists. At startup use the empty state or show that earlier commitments preserve existence. A negative origin must exclude witnesses at its current state. To exclude them at frame entry requires a separate argument for each earlier state change.

For a clause with support C and forbidden bits H, satisfaction means ((X XOR H) AND C) differs from zero. Assume the clause is original or a consequence valid for the relevant witnesses. Assume accurate masks, preserved storage, valid control flow and correct two-valued bit operations throughout.

1. **S1 and S2.** Zero support precludes satisfaction. On singleton support the previous assigned bit is determined by an earlier unit. If the new unit agrees with the forbidden value on that bit, every compatible assignment falsifies it. The singleton premise turns a nonempty overlap into complete coverage.
2. **S3 and S4.** Valid parity equations survive substitution of known bits and addition modulo two. A zero row has false parity, incompatible with a true right side. Initial units hold in every model. If extension succeeds whenever a compatible model meets the requested bits, its failure excludes every such model. The propagation contract is a premise here.
3. **N1, N2 and B3.** A witness chooses one of two complementary settings. For N2 the three exhaustive cases are x different from u, x equal to u with y zero, and x equal to u with y one. Each would require a successful trial. In the one-success case the learned pair forbids y equal to the Boolean success flag of the zero trial when x equals u. This excludes precisely the failed setting. The initial state and all prior additions must still have their stated meaning.
4. **B1 and B2.** A failed candidate supplies a falsified clause. At B1 all its variables are known. At B2 every unknown bit of that clause would appear in the active mask, since there is no known satisfying literal. If count zero implies an empty active mask, no such bit exists. Either way every compatible assignment repeats the violation. Ranking completeness is essential.
5. **B4 and B5.** Let A and B be values forced on selected bits C by probes t=0 and t=1. Assume each compatible witness agrees with its corresponding probe on C. Where A and B agree, X must equal A on C. Where they differ, X XOR A on C is zero if t=0 and C if t=1. This proves all selected XOR links simultaneously. B5 takes this path only after the common-bit path is skipped and learns at root. Rejection then uses the extension contract, including validity of earlier equations. A root consequence must remain in scope across retries.
6. **B6.** Assume every witness is compatible with its corresponding saved child. By induction on a finite returning call tree, a child with a witness cannot return false. Either evaluation order of the disjunction must therefore succeed if a witness exists. A false disjunction requires both calls to return false. Preservation of the pending sibling across the first call is a separate obligation.

For a finite trace, compose the implications from entry to each next iteration. A failed side leaves all compatible witnesses on the surviving side. A successful repair need only map any witness on the discarded side to some witness on the retained side. For a guarded repair, split by the guard bit and apply the corresponding map. For overwrite, an output clause fails exactly when the overwritten bits match the forbidden bits and the untouched input bits also match. For toggle, XOR the forbidden pattern with the toggle mask. Each relevant preimage must be excluded by a sound refutation. These steps preserve existence even if the witness changes. Induction over the finite iterations followed by the local exclusion proves frame rejection conditional on these transitions. This induction is a written argument. The SMT files check its local steps.

### Mechanical evidence

Z3 4.13.3 checked 32 site implications and 23 auxiliary obligations. Each premise set was satisfiable and its conjunction with the negated conclusion was unsatisfiable. Boolean schemas recur across builds. Bit-vector checks use their actual widths. Helpers include single remaining literal, conflicting writes, assignment update, overwrite and toggle preimages at all three widths, plus eight Boolean checks. Five weakened arguments admit countermodels when omitting an N2 case, repeating a B6 child, removing S4 unit provenance, losing B2 active coverage or dropping B5 disagreement. The checks trust Z3 and the manual translation. They do not extract semantics from C++ or produce a kernel-checked Paper 07 theorem.

The instrumented C entry point ran seven directed cases and 16,000 seeded formulas per build in combined mode. The same logical panel was reused across widths, with up to twelve active positions including the highest bit. An independent truth table over 4,096 assignments per formula checked the returned status and filtered the original models by each rejecting frame's entry mask. All 48,021 statuses agreed, including 18,615 UNSAT returns. No rejecting frame had a compatible original model. Thirteen negative events occurred on globally satisfiable inputs (4, 4, 5). These count events, including nested calls. The panel bypasses Python, certification and rewrite. Zero-hit sites have no dynamic coverage here. Reachability remains undecided.

### Remaining work

Study 32 E4 and E7 have local rule checks. E3, E5, E6 and E8 still require the implementation to supply those premises, including propagation, equation provenance, repair, storage and sibling preservation. E10 requires deriving Paper 07 engine_case from actual executions, with accepted_input and the Native adapter relation where applicable. The highest-yield next step is a source-linked proof of extend and reduce, starting with Unified-64 S4 and B3. Track the active clause or row justifying every conflict and derive the extension contract across every loop iteration. Keep E9 API status handling separate. No universal production proof, termination result or running-time bound follows here.

### Replay

Extract the kit and run the following from its directory on Linux with Python 3, libz3.so.4 and a C++17 g++ toolchain. Keep assertions enabled.

```sh
sha256sum -c SHA256SUMS
python3 -IB prove.py
python3 -IB test.py
```

Compare output with proof.log and panel.log. The smt directory contains all queries, results.json indexes the positive checks and exits.csv records the historical Paper 07 targets. The instrumented sources are built in temporary directories.
