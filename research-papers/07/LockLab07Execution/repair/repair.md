# From the C++ repair instructions to the earlier commit relation

The important assignment is the final write of the destination state in a successful call to `try_repair`. The earlier composition used `NegativeRepair.Attempt` directly as a premise at that point. [Repair.v](Repair.v) derives that premise from a record of the operand tests and successful branch behavior. It provides 17 lemmas and theorems and seven dependency reports.

## Statement

`RepairBridge.commits` accepts a width, the clause vector, the current equation database, the entry and destination states and a `RepairBridge.Commit` derivation. It returns the corresponding `ProductionLink.commit` fact. The new premise requires all clause masks to fit the physical width, plus the successful path described by `writes`. It does not assume a valid repair map, an abstract successful repair tree or the earlier attempt relation.

## Proof

1. Each call records the actual mask and value as mathematical words, a watch load and an `ExtendLink.Execute` derivation. The logical request annotates the register history. A callback lemma constructs the corresponding extension fact after the mask and value are justified. The preferred target uses the comparison of the two votes. The bitwise exclusive OR for the other trial sets exactly the opposite target value.
2. A positive refutation requires a failed extension or two recursive refutations at the same coordinate, both starting from the post-extension state. The positive cases of the short-circuit conjunction require both results. A depth-zero refutation can succeed only on a failed extension.
3. The scanner tests disjoint support, a forced successful overwrite and an incompatible request. On the remaining path it requires the positive refutation. The proof derives the exact logical request by reading the mask and sign bits. In particular, sign bits outside the test mask are irrelevant. The scan covers every clause in the list in order.
4. Direct returns carry the corresponding single, block or toggle operands. The deeper singleton case uses depth one. For a guarded return, the occupied-bit test gives three separate freshness facts. Both guard values must be visited. A failed source extension skips its side. On every surviving side, the destination extension must succeed and a recursive repair must protect the added guard. The outer call uses two guard readings.
5. The proof joins the two target trials and the nonzero repair code to construct the previous commit relation with the final destination as the assigned state.

## Source check

[repair.py](repair.py) checks both the pinned Unified source and the generated matched Native source. It uses the shared search parser and the [closed statement grammar](grammar.txt). The four method bodies in each build contribute 82 normalized nodes, including nested guards and returns. The read-only clause loop differs by copy versus const reference. A separate expression parser handles the accepted bit operations, parentheses, complements and conditional expressions. It regenerates ten bit operands and a fixed recognized vote comparison. The replay requires byte agreement with the marked Coq definitions and rejects changes to each individual normalized node, totalling 164 negative controls. This checks the recognition rules. It does not prove that the parser implements C++ semantics.

## Remaining assumptions

The positive path permits arbitrary in-range target, split and guard choices. The fuel and capture gates, the policy for selecting a ranked target, the precise order of unsuccessful trials, and conditions that can suppress an attempt are erased. A complete implementation proof must show that any actual commitment has the specified successful path and that the erased operations cannot alter its tracked data. An invocation must have a matching canonical state and the physical extension history. Earlier failed speculative calls must preserve the relevant caller state, equation vector and clauses. The proof uses the fixed code revision and assumes the intended meaning of primitive bit operations and state copies. Compilation, object lifetimes, memory safety and the full source-to-event translation remain external obligations.
