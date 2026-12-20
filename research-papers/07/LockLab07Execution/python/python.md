# Public solve calls through CPython bytecode

[python.py](python.py) compiles the two public solve methods with CPython 3.12, with optimization and adaptive disassembly disabled. It hashes the source files, decodes the bytecode through the first return and regenerates the two programs in [Python.v](Python.v). That slice contains all normal instructions executed when the checker returns None. The first conditional jump away from the slice is available only on a different checker response. The checker verifies the two branch targets, local and global indices, method and NULL bits, inline cache areas, keyword tuple, stack depth and stack height at joins against the CPython decoder. It also checks the numeric guard in the validation helper and the Unified library selector. Eighteen deliberately altered source snippets must change the decoded program or be rejected.

| Method | Decoded instructions | Cache words | Byte offset of return |
| --- | ---: | ---: | ---: |
| UnifiedSCC.solve | 32 | 69 | 200 |
| NativeSCC.solve | 35 | 85 | 238 |

## Checked statement

The Coq interpreter executes the stack, local variables, trace keyword state, cached solver, None tests, clock, argument order and normal return. Global calls use a NULL slot and a function. Ordinary methods use a receiver and a function. The two forms are distinct. The stack must contain a single answer on a successful return. A call that encounters an incompatible stack shape produces no answer. Every branch skips forward, so the number of decoded instructions suffices as interpreter fuel.

The theorem compute_path derives the exact three events on either a cold or a warm call for every input, both trace settings and both Native rewrite settings. The events are kept in reverse chronological order. The checker declines the original pair of arguments. Validation receives those arguments with the correct limit. The final engine receives the same pair and, for Unified, the actual trace setting. Its chosen reply is the wrapper result. Neither the fallback engine nor the checker is required to be a deterministic function.

The engine relation is supplied by the caller. A successful interpreted path must satisfy the contracts of each primitive event. In particular the validation guard must succeed. The theorem exact_run characterizes the resulting relation in both directions. The forward consequence forwarded recovers the engine invocation that produced the public UNSAT reply. There is no premise that a Python command interpreter returned UNSAT, that a projected solver trace already exists or that an UNSAT decision is correct.

## Trusted interface

The translator, CPython compiler, canonical disassembler and equivalence of executed specialized instructions to the baseline bytecode are trusted. The interpretation assumes standard built-in integers, stable input rows, ordinary attribute access, unmodified globals, a correctly initialized cached solver, constructor and timer behavior, validation semantics, and no interfering mutation. A decline supplies the None response at the checker call. The runtime must preserve Python values through calls and return the same answer object. The model abstracts that object by its reply and treats the engine through its call relation. This checks the public wrapper under these interfaces. A proof that arbitrary concrete interpreter executions realize them remains open.
