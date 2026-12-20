# Recursive search and return stack

[Stack.v](Stack.v) proves a transfer from individual state transitions to the earlier recursive search relation in [Search.v](../search/Search.v). For every width, policy, depth, input state and equation list, a finite transition sequence from entry with an empty return stack to a Boolean result with an empty return stack gives a derivation of the earlier relation with exactly that result and the final equation list. This covers both return values. The negative case is used by the fallback proof.

## Contract

The step relation has 18 constructors. It permits an arbitrary nonempty in-range rank order when the rank test succeeds. The two trial calls have separate states and an intervening capture test. The first successful pair sets the cache on the first loop iteration. A successful single side, common-value update, newly inserted link batch or repair returns to the loop at the same depth. A failed extension on a restart returns false. Repairs can commit only at depth zero. A true return may occur at any of the corresponding success tests.

The equation loop takes a sequence of set bits and duplicate-test results. The function `put` computes the resulting equation list and change flag. The lemma `put_trace` constructs the earlier append and skip derivation. This needs an in-range bit drawn from the appropriate mask for each iteration that is emitted. The mathematical result permits an arbitrary subset and order of these bit visits. Only actual writes matter to the change flag.

A split saves the second operand with its child depth on an explicit stack, then transfers control to the preferred operand. The stack does not save a copy of the equation list. Returning true discards the pending operand. Returning false invokes the saved operand with the current equation list. Its continuation is the parent's continuation. The return transition therefore treats a tail return of the second child as an immediate return to the next suspended operation.

The proof first gives meaning to a suspended stack. If the first operand returns false, the meaning demands a run of the saved second operand from that call's outgoing equation list. For each control position, `step_back` derives its meaning from the meaning of the next position. Induction on the finite sequence then gives `refines_with`, which also transports the three local helper contracts. The specialization `refines` keeps the same helper contracts on both sides. Neither the individual transition relation nor its finite closure assumes the recursive search derivation.

## Source comparison

[stack.py](stack.py) uses the earlier restricted syntax reader and the pinned matched Native builder from [search.py](../search/search.py). It checks 76 normalized statements and conditions in each body. The two source trees together determine the policy limits, trial argument signs, cache writes, operand order and recursive depth increment. The two-operand short-circuit form determines the interpretation of a saved operand. The generated definitions are compared with the corresponding portion of the Coq file.

The comparison detected 19 alterations per body. Examples include swapping both operands, returning a rejection early, continuing on success, reversing the trial values, changing the depth, replacing OR by AND and exchanging the cached states. The mutations bypass the initial identity check.

A separate harness compiles the two original recursive search bodies with scripted substitutes for their helpers and a small state type. For each body it compares 216 complete event logs with an independent control-flow calculation. Eight branch preference patterns are paired with 17 choices of acceptance call, including no acceptance. Another ten scripts per preference cover capture after each individual trial, two dead trials, either surviving trial, a successful repair, common-state extension success and failure, and extension success and failure after appending an equation. Both implementations agreed on all 432 scripted calls. This is a finite comparison of control flow. It exercises the inner search bodies in a harness, without running the entire production engine.

## Remaining obligations

The proof trusts the source reader and the mapping of C++ constructs to transitions. It assumes ordinary execution with valid object lifetimes, in-range scalar operations, independent local value copies, a shared equation list and no interfering writes. A real execution still needs to supply the helper effects for extension, committed repair and each final negative test. It must justify the provenance of visited bit positions and show that erased tests, timers, diagnostics, preference calculations, failed repairs and counter updates preserve the tracked state. The proof provides no total termination guarantee and no proof of generated machine code.
