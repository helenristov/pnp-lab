# LockLab · Paper 09 · Study 33
## From captured rows to three fallback engines

27 December 2026 · Path A · Working study pending independent review

**Verdict.** For valid, stable inputs the reviewed release admits a conditional source argument for snapshot preservation, buffer sizes, packed-clause meaning and routing. The checks cover the generated Native matched source, including its larger report. The six Study 32 obligations remain open at full implementation scope. In particular the unknowns include the lifetimes of all internal C++ objects, the proof of each service precondition on every failure path and a formal refinement to the Paper 07 predicates.

### Evidence and boundary

The target is the [snapshot release](https://github.com/helenristov/pnp-lab/tree/222b00ff18b47cd07c0dc854ee6000e4b4829fc1). The kit uses the 20 source identities and build record from Study 32. Its observed.json is that prior reference, while panel.log records this study. Native uses the matched program assembled by variants.py, including pairpass.py, bits.hpp and additional timing/counter code. The harness checks the generated source against matched.cpp before compilation. Its SHA-256 is b7fae9d7d189f62185d297da02c849f9f06a7886d0fc80ad8d9c1428af828bce.

Assume the Study 32 sequential caller domain, stable source through successful capture, standard options, functioning runtime and intended bindings. Assume specified CPython, compiler, loader, ABI and library behavior only for legal operations. For the local dispatch conclusion require successful allocations and a final normal checker decline that leaves the captured rows untouched. A service call's legality and the checker's universal noninterference are outstanding proof duties. Resource failure may prevent a decision.

### D1 and D2 · Input ownership and admission

A valid row has at most three distinct absolute indices in 1 through n. Each original row is a built-in list or tuple of exact integers. The outer caller slices the sequence, then takes tuple(row[:4]). For any valid row the slice is the complete row. A tuple can share identity with an immutable source tuple. Its elements are immutable integers. Each append adds one frozen row to a fresh outer container. By induction after i appends the first i rows have the same ordered values as the stable input. No mutable caller-owned row is reachable from this representation. Edits through the caller's original references after capture cannot change it. Native list capture remains privately mutable and requires that downstream code preserve it. Fast repeats capture with a 100,001-row sentinel. The copy is not atomic.

The two public solve methods pass the captured value to the checker and invoke fallback validation on a None result. Study 32 distinguishes NotImplemented delegation. Given normal validation, m ≤ 100,000 and n lies in 1…128 for Unified or 1…256 for Native. Unified chooses the 64-bit build through n=64 and the wide build above 64. Certified decisions bypass these fallback caps. Normality of rows is an input hypothesis here. The historical accepted_input predicate for every concrete invocation has not been derived.

### E1 · Packing and dispatch

| Engine | Input words per row | Maximum input bytes | Key + counter words | Result bytes |
|---|---:|---:|---:|---:|
| Unified-64 | 2 | 1,600,000 | 2 + 23 | 200 |
| Unified-128 | 4 | 3,200,000 | 2 + 23 | 200 |
| Native matched-256 | 8 | 6,400,000 | 4 + 26 | 240 |

Words are unsigned 64-bit values. Unified-64 reserves a second result word even though its key uses one. The generated Native report includes PRE, SEARCH and DEAD. A base Native harness with just 23 counter slots would be undersized for this generated program. The public calls checked here allocated the full report.

For W in {64,128,256}, let L=W/64. Literal x has index i=|x|−1, limb floor(i/64), and shift i mod 64. The support mask M contains all row indices and N contains the negative ones. Row j occupies words [2Lj,2L(j+1)), with the L support limbs followed by L negative limbs, low limb first. For all j<m this lies within 2Lm words and distinct rows are disjoint. The native list packer zeroes the array before OR updates. Python starts each row from two zeros. Disjoint indices ensure updates commute. Reassembling the limbs gives M and N. For assignment X the expression ((X XOR N) AND M) is nonzero exactly when at least one literal is true. An empty row is false. This argument preserves duplicate rows and row order, with canonical literal order inside a row.

A successful native list pack returns zero. The nonzero guard raises before returning a buffer. Tuple Fast and Adapter routes use Python packing. At the engine boundary zero means UNSAT. The proof of packing alone gives no reason to trust a negative solver result. Synchronous calls keep references to data and output during evaluation. The bounds for trace output assume a valid 32,768-byte buffer and length clipped to 32,767 before writing a terminator. The Native public paths here use null trace and capacity zero.

### E2 · Rewrite relation

Two triples with the same signed pair and opposite padding literals entail that pair by resolution. A binary pair and its sign complement force a parity relation between their variables. The parity is one exactly when the original signs match. Traversal assigns each vertex a signed representative of its component root. Induct on first discoveries. A positive root denotes its own value. An edge with flip bit f propagates the preceding sign XOR f. Each original model must respect this relation. Conflicting signs on a previously visited vertex with the same root therefore exclude all original models. Processing both directions and exhausting each component before starting the next ensures that compared representatives have the same root. The returned single empty clause is then justified.

For a consistent map, substitution preserves literal truth under expansion. Removing duplicate literals preserves disjunction and deleting a row with complementary literals removes a tautology. Hence each original model satisfies the rewrite, and each rewritten model expands to a model of the original. Each emitted row has width at most three with distinct indices. At most one row is emitted per original, and the conflict case requires nonempty input. This is a mathematical argument supported by local Boolean checks. A proof extracting the actual AdapterLink.Run witness for arbitrary Python executions is still required.

### M1 and M2 · Limits of storage reasoning

The numeric bounds cover row and result offsets, literal shifts, watch slots, Native codes, copy intervals, the trace terminator and an upper bound on clause count. Each triple support yields at most 12 cube edges, hence at most 12m binary additions. The generated pair pass has at most 4,096 successful additions because each decrements its guarded budget. The resulting conservative ceiling is 1,304,096 clauses. The corresponding four-times vote bound fits signed 32-bit arithmetic. This does not establish allocation success or all other arithmetic invariants.

Still required are per-access initialization and lifetime arguments for vectors, iterators, temporaries, recursive frames, ranking and learned equations, plus correct ownership and cleanup at exceptional exits. Live argument addresses and post-call byte equality in a test cannot exclude transient corruption. Study 31 applies only to its specified Unified-64 exceptional route. The full implication from compiled execution to the source model remains open.

### Verification record

- Z3 4.13.3 checked 37 obligations with satisfiable premises and unsatisfiable negated conclusions. The first direct variable-shift formulation exceeded the time limit. The final proof splits it into disjoint-mask clause semantics, single-bit selection, exact limb reassembly and an exhaustive basis check. Arithmetic uses integers with explicit range bounds. The copy-step and nonalias lemmas are abstract induction steps. The solver and manually written relations are trusted.
- Source checks inspect the three snapshot loops, capture and fallback expressions, Fast packing guard, C++ counter declarations and copy offsets. The actual Python pack functions passed all 896 signed singleton rows at their respective full widths. These checks do not translate general source semantics into a proof assistant.
- The instrumented public calls mutated the original containers after capture and forwarded calls to the compiled engines. There were 105 Unified-64, 109 Unified-128 and 674 Native dispatches. Independent word comparisons covered 403,248 rows and 17,777,152 packed bytes. All 804 SAT keys passed against the original rows. All 84 expected negative decisions used a five-variable core requiring both colors on every triple, impossible by the pigeonhole principle. Four maximum-row dispatches succeeded. Four over-limit calls raised the expected cap error. Eighteen simulated pack failures stopped before dispatch. Those controls replace the pack result and do not exhaust real partial-write failures.
- The actual Python rewrite and expand functions were tested on all 4,096 choices of signed relation subsets on six variable pairs, once directly and once with padding. Across 8,192 formulas with two additional triples, 786 returned maps and 7,406 reported conflicts. All 262,144 assignment comparisons passed.
- AddressSanitizer and UndefinedBehaviorSanitizer builds ran 500 cases per width, including a 100,000-row case each. A ten-active-bit exhaustive oracle checked each verdict. No diagnostic or mismatch was reported on these 1,500 cases. LeakSanitizer failed to initialize in the tracing environment and was disabled for the completed run. Leak freedom is open. The sanitizer builds use -O1 and separate harnesses.
- All three fallback engine load-request hashes matched Study 32. Both generated Native builds agreed. The checker and packer raw hashes differed from Study 32. Two fresh builds of each helper agreed in their .text sections and differed only in temporary source path and GNU build ID after the specified comparison. The old helper bytes were unavailable for that comparison. This observation cannot certify identity with those historical helpers or prove symbol binding.

### Next proof target

Connect actual Python and C++ call events to these relations, including cache and error paths. For the generated pair pass include the two additional rejection sites at matched.cpp lines 448 and 458 in Study 34, together with proofs of the validity and lifetime of each inserted binary clause. Carry M1 and M2 forward explicitly. No repository files changed.

### Replay

Use a separate checkout of the pinned release and the extracted kit directory. The public panel uses CPython 3.12 with development headers, Linux x86-64 and GCC 14.2. Rebuilding on other CPUs can change the Native image. The checks require libz3, GNU objcopy and sanitizer runtimes. Scripts compile and execute the specified release in temporary directories. The panel writes a local checker copy. Review code before executing. Preserve logs before rerunning.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB sourcecheck.py /path/to/pnp-lab
    python3 -IB panel.py /path/to/pnp-lab
    python3 -IB rewrite.py /path/to/pnp-lab
    ASAN_OPTIONS=detect_leaks=0 python3 -IB sanitize.py /path/to/pnp-lab
    python3 -IB compare.py /path/to/pnp-lab
    python3 -IB packcompare.py /path/to/pnp-lab
