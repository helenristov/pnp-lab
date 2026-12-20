# Negative paths through Engine::solve

The wrapper calls a C++ engine with the vector it loaded. A negative return at that site needs a reason. [Solve.v](Solve.v) proves that every finite path from entry to a false return in each annotated graph yields the earlier engine derivation, provided each visited edge satisfies the local transition relation.

## How to inspect the graphs

[The API checker](../api/api.py) requests pre-optimization GIMPLE dumps from GCC for the pinned builds. [The translator](solve.py) validates the complete solve-body digest for each width. It parses branch targets, jumps, return sites and assignments to the Boolean result variable. It labels certain lines with operations according to a manually reviewed table of line numbers. It contracts straight-line stretches of silent steps and assigns a phase to each retained vertex. It checks that every tagged line and return is reachable as a graph vertex. Graph reachability allows paths whose branch tests could never simultaneously hold.

| Implementation | Vertices | Edges | Back edges | Return sites |
| --- | ---: | ---: | ---: | ---: |
| Unified 64 | 39 | 48 | 1 | 6 |
| Unified 128 | 39 | 48 | 1 | 6 |
| Native 256, shared by both routes | 84 | 112 | 5 | 10 |

The flow files under results/solve record the original line number for each retained vertex, the events and the phase map. The replay regenerates the tables and compares the resulting Coq text with the shipped file.

## Proof

A path consists of graph edges with store transitions, followed by a return at a listed terminal. The path does not read the phase labels. The proof of `checked` verifies the entry phase, the endpoints of all 208 edges and the terminal phases. For each phase, `Need` describes what the unexecuted suffix must justify to end with false. A successful exit cannot supply this evidence.

The proof `backward` transfers that obligation across one edge. During the unit loop it reconstructs the row-by-row history, using an enumeration of the set positions to justify population counts. During the Native pair pass it records the initial trial, any appended pairs, and the opposite-value trial if required. Either a failed first trial or two failed secondary trials can force the opposite value. A negative search return requires an execution of the search callback. Induction on the finite path, followed by the entry check, gives `from_entry`. There is no fixed unrolling limit.

## Remaining obligation

The tags and operation meanings are supplied by the translation. The graph proof requires the effect of each executed operation, including the branch conditions and the correct inputs and results for helper calls. An omitted operation must preserve the tracked state. In particular, a silent edge is an identity on that state. The digest pins a dump but cannot certify the proposed meanings. Establishing those facts for machine executions through compilation, integer operations, aliasing and storage remains open.
