# From compiler control flow to API return histories

[Api.v](Api.v) checks the status flow across the C entry point and the Python status decoder. Earlier work enumerated seven candidate event histories and checked each in Coq. The new result proves that every finite return of the extracted control graph produces an event history on that earlier list. The inductive graph execution never assumes membership in the list.

## Source and graph

[api.py](api.py) checks fourteen source digests, calls the pinned Python builders and adds a GCC dump option. The output represents the C++ entry point before optimization, while the solve call and its Boolean return are still explicit. Both Native routes are built and must agree. Each nonblank, noncomment line in the wrapper dump has its own address. Declarations, labels, braces and instructions unrelated to the status can contribute silent steps. All explicit gotos and conditional branches supply edges. The compiler's unreachable trap and final closing brace have no outgoing edges.

| Build | Addresses | Arcs | Back edges | Return sites | Proposed address and history pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unified 64 | 213 | 221 | 1 | 5 | 272 |
| Unified 128 | 237 | 245 | 1 | 5 | 300 |
| Native 256, both routes | 260 | 269 | 1 | 5 | 316 |

The instructions retained in the status projection read and set the Boolean returned by the engine, test it, write the integer temporary, set an error or copy the temporary to the result. Branches unrelated to the status can take either direction, which overapproximates normal paths. A caught exception starts at a separate handler entry with no recorded invocation. This projection erases its prefix because the handler overwrites the result with −1 and raises an error through the decoder. A normally returning unsupported operation or a different exception path is outside the stated correspondence.

## Proof and certificate

- The source checker proposes a set of status-event prefixes at each address, including prefixes for infeasible combinations of tests. It emits the graph and proposal into [Api.template](Api.template) and compares the generated source byte for byte with the assembled proof module.
- The Coq predicate `verified` checks both entries, closure on **every arc** for every proposed source prefix, and membership of each completed history in the earlier `NegativeApi.paths`. The computation of `certificate_checked` is reduced by the kernel for the four routes. The certificate generator's length guard aborts generation on unexpected event growth. It places no limit on the number of graph steps in the proof.
- `Reach` is a finite, unbounded small-step relation over a program counter and three registers. A test of the engine value must agree with the stored Boolean. `step_simulates` relates each operation to the earlier event interpreter for an arbitrary remaining suffix. `any_prefix` proves the invariant by induction on a path, including the loader back edge.
- The Python AST extractor retains the allowed result integers and both conditional status labels. `python_agrees` proves agreement with the earlier decoder for all integers. The integer datatype represents each nonnegative integer directly and −(k+1) by a negative constructor with argument k. Only 0 and 1 are accepted.
- `public_trace` reconstructs a path, a Boolean call result and an integer class for the earlier theorem. `public_unsat` therefore requires a recorded false engine result on every projected public UNSAT return. Neither proof assumes that the engine itself decides correctly.

The replay alters six temporary Python trees and six temporary GCC dumps. Each alteration must be rejected or produce a changed projection. An independent consistency check explores register states for both possible engine values in each build. It requires ordinary positive and negative return values to be possible in the corresponding projection, along with the error outcomes. These controls establish feasibility in the projection only.

## Remaining source assumptions

The Python parser, recognition rules and lowering from GCC text to the graph remain trusted. The proof requires unobserved operations to preserve the tracked registers and status, the same Boolean at invocation and return, the proper loader and the expected foreign-call signature. It assumes ordinary Python dictionaries and integer values, valid lifetimes and noninterfering buffers. It does not verify the compiler, the complete CPython or C++ execution semantics, or machine code. The actual argument passed to the engine and the meaning of a false solve result need separate proofs.

The replay saves the three wrapper dumps, the source address tables and arcs, the proposed history sets, the register consistency controls and the extracted decoder data alongside the outcome. File hashes and graph counts refer to the pinned GCC 14.2 build. Another toolchain can emit different graphs and require a fresh projection.
