# LockLab · Paper 09 · Study 31
## Seven saved words across exceptional cleanup

27 December 2026 · Working study pending independent review

**Result.** For the pinned Unified 64-bit fallback, the solver instructions reachable from either selected exception landing pad preserve the six saved registers and return address under the service contracts below. Every execution reaching the error epilogue in this model returns to its immediate native caller with the correct stack pointer and signed C status −1. This advances the conditional return argument in Study 29. The universal claim across actual runtimes and both flagships remains open.

### What the check covers

The unchanged Study 26 image has SHA-256 `5613fb93c6ee9285831667190952e645c12a385f2a0fa889da6071549061aeb9`. The selected exceptions escape the allocation in the append helper at 0x37d8 during formula growth, watch registration or initial temporary allocation. Study 28 examined a signed triple with three opposing unit clauses, tracing disabled. This study reuses its exception-table reader. Its prior replay already checked register restoration on two variable layouts. Here we check an overapproximation of control flow from both landing pads, including edges that the original panel skipped, and independently sample the native frame.

### Preconditions

1. The loaded code, relocations and instruction meanings agree with the archived image and GNU disassembly. Stack addresses are valid and do not wrap. At the failed request the original saved words are still intact. The unwinder follows the decoded tables, preserves these words and installs the indicated landing context.
2. Each external service returns to its indicated successor with balanced stack and preserved callee-saved registers. Its writes lie in child storage, separate runtime or heap objects, or authorized local storage disjoint from the save area. This applies to deletes, stream and locale destruction, and both catch helpers. Their internal implementations are outside the instruction checker. The weaker condition of equal contents on return suffices for final restoration but cannot guarantee preservation throughout a call.
3. The initialized stream construction table supplies virtual-base displacement 112 at the indexed store. The native observer checks this binding. The watch-loop termination argument also requires the frame pointer at offset 32 to retain its initialized value and the loop registers to survive service calls. No reentrant mutation, second exception, forced unwind, asynchronous interference or process failure is modeled.

### Derivation

Let S be the stack pointer on entry to the C function. The six pushes and 5,352-byte reservation give B = S − 5,400. The failed allocator call starts at B − 72. Undoing its return slot and the decoded 64-byte append frame recovers B. The enclosing canonical frame address is B + 5,408 = S + 8. The seven words at B + 5,352 through B + 5,400 hold RBX, RBP, R12, R13, R14, R15 and the return address respectively. Together they occupy the half-open interval [B + 5,352, B + 5,408).

The checker traverses both landing pads (0xe7cd and 0xe83e), following both outcomes of all six conditional branches. The 78 instruction addresses before the epilogue have 84 edges, with nine external call sites represented by their return edges. These counts include paths infeasible for some inputs. Eight explicit stores plus nine call pushes give 17 direct writes. Each push writes [B − 8, B). The highest direct store ends at B + 5,088, leaving 264 bytes before the first saved word. The indexed store at 0x277b uses 4,968 + 112 = 5,080. The conditional argument depends on this displacement. No other decoded prefix instruction changes the stack pointer.

For each store, Z3 checks arbitrary byte memory, an arbitrary protected index and an arbitrary byte written within that store. The eighteenth query checks the generic external write contract. All premises were satisfiable and all 18 negated conclusions were unsatisfiable. An explicit worklist propagates relative stack position and a 56-bit damage mask to a fixed point. Its invariant holds at both pads and every successor, including the watch loop back edge. Induction on finite prefixes therefore covers any number of iterations. Each of 56 single-byte overlap controls and a simulated eight-byte stack drift failed this invariant as intended. Nine separate SMT controls admitted counterexamples.

The only cycle uses a cursor starting at B + 0x1338, moving down 24 bytes per visit until B + 0x738. The sentinel comes from B + 0x660 plus 0xd8. The loop makes 128 visits under the stated contracts. Removing its back edge leaves an acyclic graph. Completion further requires all reached services and memory operations to complete.

At 0xb590 the epilogue sets the error status, adds 5,352 to the stack pointer, transfers the status to EAX before restoring RBX, pops the six registers, and returns through the seventh word. Symbolic slot evaluation gives S + 8 after return. This supplies the Study 29 restoration condition for the modeled cleanup segment. The C caller may be a foreign-function bridge. Python exception delivery requires separate bridge and wrapper guarantees.

### Native observations

The assembly caller records the actual six incoming values, expected return address and pre-call stack pointer before invoking the archived function. The extended Study 28 observer compares the seven words and frame anchor during selected allocation, copy, release and catch events. The caller checks all six restored registers and its stack pointer at the expected return address. The harness also checks the stream displacement and the watch sentinel base at the injected failure.

| Observation | Result |
|---|---:|
| Controlled allocation exceptions with status −1 | 126,720 |
| Normal controls with status 0 | 12,672 |
| Seven-word checkpoints across both groups | 1,932,480 |
| Saved-word comparisons | 13,527,360 |
| Completed caller returns | 139,392 |
| Observed mismatches | 0 |

There were 66 support/width layouts, eight sign masks, 24 clause orders and ten failure ordinals plus one control each. These are finite samples with substituted allocation services and a native caller. They cannot exclude transient changes between checkpoints. The normal controls exercise a different return path. The experiment does not run Python's public solver API.

### Replay and limitations

Use an isolated matching Linux x86-64 environment with Python 3, GNU binutils, libz3.so.4 (reference Z3 4.13.3), GCC 14.2 and the compatible libstdc++ ABI. Inspect the source before running the optional native observer, which loads the supplied historical shared object and injects exceptions into its own process.

    sha256sum -c SHA256SUMS
    python3 -B verify.py
    python3 -B native.py

The first script uses metadata28.py, extracted from Study 28, and regenerates queries.smt2. The second extends base.cpp from Study 28 in a temporary directory and links caller.S. Logs are included. The checker trusts the Python models, binutils, Z3, the OS and toolchain. Study 29's Coq proof was not recompiled or linked into this checker. Prior packages are available in [Paper 09](https://github.com/helenristov/pnp-lab/tree/main/research-papers/09).

The next missing evidence concerns the unwinder and service bodies, especially the effects of catch completion on the still-live frame. A proof for Unified-128 and Native-256 requires separate image-specific analyses. No production code was changed.
