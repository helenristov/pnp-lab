# LockLab · Paper 09 · Study 32
## A trusted computing boundary for Native-SCC and Unified-SCC

27 December 2026 · Path A · Working study pending independent review

**Result.** We specify the runtime contracts for a conditional source-level correctness theorem, including who must establish each precondition. The finite protocol model satisfies its routing and error-separation invariants. Source checks cover selected guards. Universal refinement from the running software to the protocol and Paper 07 remains open.

### 1. Target and scope

Reference release [222b00f](https://github.com/helenristov/pnp-lab/tree/222b00ff18b47cd07c0dc854ee6000e4b4829fc1). The target is an ordinary invocation of UnifiedSCC.solve or NativeSCC.solve on standard instances, with documented options. The configuration records solver, rewrite flag, trace flag, requested and resolved backend, engine width, container type, cache state, source identities and execution environment. The model collapses auto selection to its resolved backend and abstracts trace effects into service calls. Instance construction failures, the CLI, standalone engines and decision-only helpers require separate claims.

Use exact built-in list/tuple containers, exact integer n ≥ 0, ordered rows of zero to three nonzero signed integer literals with distinct absolute indices in 1…n. Repeated whole clauses are allowed. Assume caller stability through capture. Let F be that entry value. After successful capture the proof must establish continued ownership of the copied value. The caller may then edit the original. Use sequential invocations, ordinary immutable options, stable imports and no hostile callbacks or concurrent edits to the solver.

For a route-independent decision target take n from 1 through 128 for Unified and 1 through 256 for Native with at most 100,000 rows. Unified uses 64 bits through 64 variables and 128 bits thereafter. Extend the target to representable larger or zero-variable inputs only when the checker decides them within the resource contract. A declined input outside the fallback caps must raise an error. Support for every mathematically binary-equivalent input is not assumed.

### 2. Trusted runtime and retained proof duties

In the following contracts a service guarantee applies **only after the implementation proves its call preconditions**. An invalid access or broken precondition is a proof failure. It cannot be discarded as an inadmissible solver execution.

| ID | Trusted behavior | LockLab still has to prove |
|---|---|---|
| R1 | CPython implements ordinary integer, slicing, iteration, object lifetime, identity, import and exception semantics. | Input validation, copying, ownership, alias isolation, backend and cached-object selection, correct data flow on every path. |
| R2 | ctypes, the CPython C API and the x86-64 System V ABI implement correctly declared calls, returns and reference operations. | Exact signatures, GIL requirements, argument identity, lengths, live buffers, result widths, reference discipline, interpretation of every status. |
| R3 | The compiler and linker preserve defined C++17 behavior under the recorded flags, including the specified compiler extensions. Loading resolves the intended symbols in a stable environment. | Exact source generation, header and binary selection, valid shifts, indices and arithmetic, absence of undefined behavior, lifetime, alignment and aliasing. Build comparisons are evidence for identity. |
| R4 | Allocators return fresh disjoint storage or signal failure as specified. Valid frees retire only their allocation. Containers, sorting and copy operations obey their contracts. | Capacity and initialization, checked sizes, legal ranges, comparator requirements, valid iterators after growth, ownership, release once, handling of failure. |
| R5 | Runtime calls respect their specified writable regions and preserve live caller storage outside them. Balanced calls restore required registers and stack state. The unwinder follows valid metadata and implements defined exception cleanup. | Show the actual service, argument ranges, disjoint protected lifetimes, cleanup order, valid catch path and error propagation. No assumption that solver-generated writes are safe. |
| R6 | Streams, locales, clocks and OS services obey their APIs, including permitted failures. Hardware executes the ABI and supported CPU instructions faithfully. | Handle actual stream and clock results safely, bound conversions and logging, exclude invalid accesses and prove that observations cannot change decisions. |
| R7 | For the total-decision theorem, sufficient stack, heap, time and output capacity, eventual service completion, and successful build/loading are supplied. | Finite solver progress, bounds on required storage, resource accounting and correct decision production. For recoverable failure claims require enough resources for delivery and cleanup only. |

For a runtime write event with authorized writable set W and protected set P, the caller must establish W ∩ P = ∅. The service guarantees that each intermediate write is contained in W when prefix preservation is needed. For final restoration only, an equal-on-return contract can suffice. Neither version grants preservation of an incorrectly identified or aliased object. The runtime contract excludes process termination, uncatchable resource exhaustion, asynchronous interference and a second fatal exception during unwinding. Compiler correctness is trusted for the source-level theorem. Exact instruction history remains a stronger claim.

### 3. Formal target

Define Exec(c,F,τ) independently by execution of the pinned public entry under configuration c, starting with F. Include solver faults, infinite paths and error returns in the execution universe. An observation records entry, capture, checker events, optional delegation, decline, selection, transformation, packing, engine return, reconstruction, publication or exception as applicable. No mathematical answer is used to determine membership. The execution semantics and extraction of these events for arbitrary real calls remain proof obligations.

Let M(F) denote all satisfying bit strings of length n. For every invocation under the caller conditions and runtime contracts, the proposed end-to-end theorem requires the following.

1. Every reached service call satisfies its preconditions. Every source step is defined. Every actual event trace refines the route specification.
2. A published SAT key belongs to M(F). A published UNSAT result implies M(F) is empty, including after transformation. For a declined UNSAT run derive Paper 07's accepted_input and engine_case on its actual parameters.
3. A terminal operational failure cannot produce a mathematical verdict. Explicitly authorized recovery, such as auto backend selection, may continue only by a justified route. A failed packing buffer cannot be dispatched.
4. With R7 and valid supported inputs, every maximal execution ends in exactly one correct decision. This statement additionally rules out silent divergence. Without the success-resource premise retain safety and specified recoverable error behavior.

These are theorem goals. The trusted base contains no assumption about SAT truth, certificate validity, correct branch selection, model repair, faithful packing or successful solver termination.

### 4. Mechanically checked protocol

The executable transition relation in boundary.py uses states (phase, final decline, packed, raw status class, result origin) and a fixed configuration. A fresh call starts at capture with no outcome. Reachability is the least set containing that state and closed under every listed transition. The checker enumerates all reachable states and outgoing edges with a worklist. Because the state space is finite, exhaustion plus the invariant tests checks every modeled path. The internal search is abstracted to a single nondeterministic return. Internal divergence is outside this safety model.

- Only C++ NotImplemented delegates to the Python checker. A final None permits the fallback cap check. A checker decision can return without loading the engine.
- Native direct list packing uses pack_rows where zero means success. Tuples use Python packing. Adapter invokes the rewrite and uses Python packing. Unified packs for its selected width.
- On the engine route, 0 permits UNSAT, 1 leads to witness checking, and every other signed return enters the error state. Adapter also requires expansion followed by the original-input check. The check events describe protocol order, without assuming the checks are semantically correct.
- Exceptions at the modeled stages end in error. Any optional recovery inside an abstract step must be justified separately when refining the model.

The four fallback configurations, two resolved checker types, two outer container types and two cache states give **32 configuration labels, 752 reachable labeled states and 1,004 transitions**. These are protocol counts. Five deliberate changes were rejected, covering premature fallback, failed pack dispatch, misclassified status, exception conversion and skipped expansion. Both checker verdicts remain possible for the same abstract invocation. This is a deliberate test that the boundary alone cannot establish truth.

The guards.py script checks released Python syntax trees for the checker delegation body, the two public decline guards and three C status fragments. Under ordinary integer semantics the fragments reject every value outside {0,1} before their status expression. Zero maps to UNSAT and one to SAT. The checks do not establish that the raw integer came from the correct engine call or that every caller relays it unchanged.

### 5. Release evidence and correction to Study 30

Twenty source blobs matched the selected GitHub revision. A temporary reconstruction ran 42 successful public calls across Unified, Native direct and Native rewrite, including three checker decisions above engine width. Three additional declined over-limit calls raised ValueError. The panel includes list and tuple inputs, traced Unified calls, selective backend coverage, and a Native rewrite with actual merges. Repeated small formulas and option variants are counted separately. These observations do not exhaust the 32 abstract configurations. The observer recorded requested library files before ctypes loading and selected mapped libraries. It does not prove memory identity or all symbol bindings.

| Component | SHA-256 prefix observed |
|---|---|
| Unified 64 | 5613fb93c6ee9285 |
| Unified 128 | 9bae1dd20c607cad |
| Native matched 256, direct and rewrite | d567e5ecac9e30d5 |
| Native list packer | 95cf64f66c9bb847 |
| C++ certification extension | c3b068f1a33bc190 |
| Generated Native matched C++ | b7fae9d7d189f621 |

All three fallback images agree with the Paper 09 archived identifiers on this host. Native uses a CPU-specific build. Porting this evidence requires renewed build and ABI checks.

**Study 30 coverage correction.** Its 256-bit harness compiled the base source at -O2. The released Native paths use variants.build('matched') with -O3 and -march=native, a root pair-probing pass, a search wrapper and extra timing counters. Study 30's mask lemmas remain useful. Its native panel does not verify the generated program. The generated preliminary rejection sites at matched.cpp lines 448 and 458 correspond to the two Native-specific origins already counted in Paper 09. They must remain in Study 34. Study 31's seven-word results apply to the selected Unified-64 exceptional route only.

### 6. Proof register and acceptance standard

The accompanying historical register has 20 IDs. ownership.json assigns each to one proposed primary study for tracking. Assignment does not close an obligation.

| Study | Primary IDs | Required evidence |
|---|---|---|
| 32 | T1, T2 | Reference configuration and abstract trace boundary specified here. General execution extraction and deployment identity remain open. |
| 33 | D1–D2, E1–E2, M1–M2 | Derive domain, capture, dispatch and ownership for all builds, including generated code and service preconditions. |
| 34 | E3–E8, E10 | Establish reachable transitions, 32 negative origins and composition with the actual Paper 07 predicate. |
| 35 | E9, W1–W2 | Verify both checkers, SAT witnesses, rewrite reconstruction and status propagation including recoverable errors. |
| 36 | W3–W4 | Compose total correctness, audit all remaining assumptions and mark stronger history or runtime-internal claims explicitly out of scope. |

The final review should reject any theorem that assumes the validity of the solver result, excludes implementation faults by definition, or treats the finite panel as universal evidence. Tool trust for this study includes Python, its AST reader, the file identity checks and the handwritten transition specification. No new Coq compilation or universal production refinement proof is claimed.

### Reproduction

The ZIP includes the specification, original audit table, generated Native source, observed hashes and logs. Use a separate checkout at the linked release for the two implementation checks. On Linux x86-64 with CPython 3.12, its development headers and GCC 14.2, run the following from the extracted package. The observer compiles and runs the pinned checkout in a temporary directory and refreshes its local evidence files. Preserve the supplied logs separately if comparing another host.

    sha256sum -c SHA256SUMS
    python3 -IB boundary.py
    python3 -IB guards.py /path/to/pnp-lab
    python3 -IB observe.py /path/to/pnp-lab

Prior work is indexed in [Paper 09](https://github.com/helenristov/pnp-lab/tree/main/research-papers/09). Studies 30–32 are working supplements pending independent review. This study changes no solver or repository files.
