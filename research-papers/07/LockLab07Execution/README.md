# LockLab Paper 07 · From operational traces to the UNSAT proof

**Verification supplement · 20 December 2026**

[Working paper 07](../) · *Pending independent review* · [Verification guide](../CHECKS.md)

Can every real return of UNSAT after a checker decline be projected into the verified model? **That implication remains open.** This supplement proves the projection from an operational model of the public methods, packing, loading, engine control flow and search. It also checks parts of that model against the pinned implementations. A valid operational trace still requires evidence about the meanings of the executed instructions and their effects on memory.

## Claims and evidence

| Starting point | Conclusion | Status |
| --- | --- | --- |
| An actual negative fallback execution in CPython and compiled C++ | A corresponding instance of ExecutionBridge.Run for the same build, input and flags | Open |
| ExecutionBridge.Run with a matching checker decline | ProductionLink.Execution | Coq theorem ExecutionBridge.projected |
| ProductionLink.Execution | A rejection derivation for the original formula | Earlier Coq theorem ProductionLink.correspondence |
| ExecutionBridge.Run | The original formula has no model | Coq theorem ExecutionBridge.no_false_unsat |
| One four-clause contradiction run through four production routes | The observed arguments, row bytes and return codes match the expected values | Finite replay, 24 traced calls and 12 controls |

Read the [composition](Bridge.v) first. The [combined Coq development](LockLab07Execution.v) includes the [preceding proof](LockLab07Correspondence.v) byte for byte. Only the combined unit should be compiled. The source fragments are included for review.

## What the implication requires

The intended inputs are stable normalized signed clauses of length at most three. Each variable index lies within the declared range, with distinct indices per row. Repeated rows and unused declared variables are allowed. The normal form predicate checks range and distinctness. It does not impose a separate length limit. The modeled wrapper enforces a declared count of 1 to 128 for Unified-SCC or 1 to 256 for Native-SCC and at most 100,000 rows. The four routes are Unified 64, Unified 128, Native Fast and Native Adapter, which share three engine builds. Only finite UNSAT returns following a normal checker decline are in scope.

1. The bytecode interpreter executes a modeled call, with a selected route and permitted primitive effects. Its proof recovers the input forwarded to the fallback, limits and answer. The composition theorem accepts any checker history whose dispatch yields no decision. For the soundness corollary the old model needs just one such history, so the proof instantiates it with a declining route. This construction does not recover the actual sequence of checker calls from a runtime.
2. For the Adapter, the existing signed traversal and rewrite relation must hold. The proof derives normality of the emitted rows. The packing trace emits a row into a logical memory for each input row. The proof derives the count and buffer, then shows that a negative wrapper path invokes the engine with the entire ordered vector and gets false. The loader also has an explicit path for each count if the supplied callback permits false.
3. The engine path must obey the graph edges and their effects. It can reject during initial processing or use the search stack. The proof reconstructs the older engine execution from the path. It handles unit processing, reduction, initial extension, Native pair trials and the final call into search. A search rejection must have evidence for its local steps, including terminal tests, any committed repairs, extensions and recursive returns.
4. This derives the older service and execution predicates. Neither is an input to the new theorem. The previous proof transports rejection to the original formula even after a rewrite. The proof does not rely on a solver test, an SMT result or a hash comparison as a logical axiom.

## Review map

| Component | Evidence and limitations |
| --- | --- |
| [Python](python/python.md) | 67 decoded public-method instructions, with stack, calls, cold and warm paths. |
| [Adapter](adapter/adapter.md) | Output variable bounds and uniqueness from the modeled rewrite. |
| [Public API](api/api.md) and [loader](loader/loader.md) | Status origins and ordering over 735 wrapper arcs, including arbitrary row counts. |
| [Engine](solve/solve.md) | Backward proof for finite negative paths across 208 extracted arcs, including Native's pair trials. |
| [Extraction](extract/extract.md) | Indexed reads and bit updates, with 1,200 separate compiled cases across the three widths. |
| [Search](stack/stack.md) | Stack operations and mutable sibling state. The 432 scripted calls use substitute helpers. |
| [Terminal tests](rank/rank.md) | Used masks, failing rows, active count and bounds on candidate positions. |
| [Repair](repair/repair.md) | Obligations for a successful change to the destination state. |
| [Observation](observe/observe.md) | Live Python and foreign-call boundaries, with details on what was and was not observed. |

The observed formula consists of three negative units and one positive triple on the same three variables. A call with 65 declared variables exercises the 128-bit path with unused high positions. Both checker backends declined in the observed runs. There were 96 row observations and 712 opcode events in total. The example exercises one contradiction under different settings. It cannot establish coverage of all fallback paths, repairs or bit positions.

## What a production theorem still needs

A proof of the first row should start with a semantics of the supported platform and the real entry point. It must construct an operational trace from a return, including the following facts.

- Establish the selected engine and checker outcome from the loaded Python objects and CPython operations. Prove the ordinary-call assumptions about attribute access, argument evaluation, cache state, input stability and foreign-call marshalling.
- Relate the actual addresses, pointer lifetimes, widths, shifts, array accesses and vector appends to a single consistent memory. Justify all input conversions and the effect of the optional Native rewrite.
- Justify the mapping from C++ operations to the graph annotations. The recognizers and line tags are trusted translations. The graph uses pre-optimization GCC output. Retaining visible control flow alone cannot establish that omitted operations preserve the tracked state, or that optimized code refines the same transitions.
- For extraction, prove that the actual grouping and sorting yield indexed reads with the required mask identity. For propagation, derive the loaded watches, exact register bits, requests and extension steps required by ExtendLink.Call, including the ReduceLink.Exec callback. Relate each accepted repair, final test and stack update to the same evolving store.

One useful next target is a proof for a single passing row across the foreign-call boundary, with explicit addresses, followed by a loop invariant for all rows. That establishes the real read operation needed by the generalized loader theorem. A complete result would still require the other steps above.

Theorems about soundness of a positive certification decision, SAT answers, resource failures, total termination, running time and P versus NP are outside this supplement. No solver implementation was changed.

## Replay

[Source revision 476670a](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141) supplies the unchanged [Paper 06 source archive](https://github.com/helenristov/pnp-lab/raw/476670a17efd81ee4e2e1e8d944432db8da66141/research-papers/06/LockLab-Repair-Verification-Source.zip). The [included archive](../LockLab-Repair-Verification-Source.zip) is already in the parent directory. Keep it zipped. Its SHA-256 is `d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0`. The proof-only replay needs no solver checkout.

The recorded environment used Linux x86-64, CPython 3.12.16 and development headers, g++ 14.2.0 (Debian 14.2.0-19), shared libz3.so.4 version 4.13.3.0, Node.js 24.24.0 and jsCoq 0.17.1. The jsCoq command uses a 6,400 MiB Node heap ceiling and a 4,096 KiB stack setting. The default heap was insufficient for the combined proof here. Some builds use native CPU features. Different compilers can produce unrecognized dumps. A prospective update needs manual review of the translation. Use an unprivileged environment, because the replay compiles and executes pinned code. Run all commands from the kit root.

```sh
sha256sum -c SHA256SUMS
npm ci --prefix tools --ignore-scripts --no-audit --no-fund
python3 -IBS replay.py --mode coq --coq tools/node_modules/.bin/jscoq --out proof-only
python3 -IBS replay.py --mode source --source ../LockLab-Repair-Verification-Source.zip --out source-only
diff results/coq.json proof-only/coq.json
diff results/source.json source-only/source.json
```

Use fresh output directories. A compatible native coqc can also be used. The checker version will differ. The [proof summary](results/coq.json) lists 503 named lemmas and theorems in the combined unit, plus a separately declared corollary outside this count. The [checker log](results/coq.log) contains 257 closed dependency reports in source order. Closed dependency reports leave each theorem’s explicit premises intact. The [source summary](results/source.json) records nine checker outcomes, versions and digests. The test results are separate from the theorem.
