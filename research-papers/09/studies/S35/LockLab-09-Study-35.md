# LockLab · Paper 09 · Study 35
## Conflicts and forced bits in extend and reduce

27 December 2026 · Path A · Working study pending independent review

**Verdict.** We obtained a conditional source argument with machine-checked local steps and a bounded exhaustive result on the actual functions. Universal refinement of reachable executions remains open. This follows Study 34's recommendation and continues E5 and E6. The previously planned checker and return-status work is still outstanding.

### Local theorem

Fix the formula supplied to the fallback engine. A witness satisfies it and agrees with the known bits K of state V. For extend it must also agree with the requested assignments. Require V outside K to be zero, fresh zeroed units, separate live storage, legal indices and bit operations, and valid clauses and equations for all relevant witnesses. Assume defined, sequential execution as in Study 32. Then a false result excludes such a witness. Every newly forced bit agrees with each such witness. Decisions supplied by a caller are hypotheses. A successful extension alone need not prove satisfiability.

**Reduction.** Unified lines 129–155 and generated Native lines 125–151 substitute known bits into each parity equation. For witness X, write dot(M,X) for the parity of the intersection. The residual right side is the old right side XOR dot(M,V). This follows by partitioning the support into known and unknown bits. Adding a pivot row preserves the equation by linearity and cancels the highest set bit without introducing a higher bit. Induction over the descending highest index proves the stored rows remain necessary. A zero row with right side one excludes every witness.

In increasing pivot order each row depends only on free bits and earlier pivots. Express each earlier pivot as its candidate value XOR the dot product of its dependency mask with the free part of X. For the new pivot, XOR the free support in rest with the dependency masks of its earlier pivots. This is exactly the dep accumulator. XOR the row right side with the parity of rest intersected with candidate to obtain the constant. Candidate starts with V and all unprocessed pivots zero, so OR writes that constant correctly. Substitution proves the same expression for the new pivot. Zero dep therefore forces the candidate bit. A nonzero dependency need not imply freedom under the original clauses.

**Extension.** Unified lines 158–186 and Native lines 154–182 reject inconsistent overlap. A compatible merge preserves canonical state. For any visited valid clause without a known satisfying literal, a witness must satisfy a remaining bit. An empty remainder excludes it and a singleton forces the complement of the forbidden bit. The pending loop only schedules newly fixed bits after the initial request. Reduction then either excludes the witness or submits necessary fresh bits for the same merge. Induction over finite iterations preserves the witness. A missed watch could lose a deduction. A spurious watch could create a false one.

### Mechanical checks

Z3 checked 15 Boolean steps and seven mask obligations at each width. Every premise set was satisfiable and every negated implication unsatisfiable. The fold and pivot inductions above are written arguments. The solver checks their component identities. It does not interpret C++ control flow.

The unmodified routines in the Study 34 sources were invoked directly at positions 0, width/2 and width−1. Per build, all 65,536 subsets of 16 possible signed parity rows, including empty support, were tested in numerical row order against all 27 canonical states. All 1,769,472 reductions matched the truth table for conflict, exact newly forced bits and candidate membership on success. Each build reported 1,754,106 conflicts and 21,132 forced bits. All 334,611 combinations of one clause, zero or one parity row, prior state and request passed the one-sided extension checks per build. There were 248,601 rejected requests per build. Other row orders, multisets and longer clause sequences are outside these exhaustive domains.

The instrumented combined-mode panel reused Study 34's 16,007 cases per build. The comparison set for each call consists of original models consistent with the entry state and any requested bits. The harness checks forced clause bits immediately, parity results at reduction return and their preservation against the enclosing request. It checks failures against empty comparison sets. Counts include repeated events.

|Build|extend calls|reduce calls|Clause conflicts|Parity conflicts|Clause bits|Parity bits|
|---|---:|---:|---:|---:|---:|---:|
|Unified-64|131059|11211|26515|24|216381|243|
|Unified-128|131059|11211|26515|24|216381|243|
|Native-256|130502|11788|27904|24|215893|255|

No request-overlap conflict occurred in the panel. The exhaustive extension test includes conflicting requests. Among the 649,396 forced-bit events, 216,609 clause bits and 450 parity bits had nonempty comparison sets. Empty sets make preservation vacuous. No violation was observed.

Four deliberate precondition violations per build produced misleading outcomes. A stale one outside K survived an OR write, a nonempty units buffer retained a spurious bit, a fabricated contradictory equation produced a conflict and a fabricated watch rejected a valid request. These are synthetic internal states. No production path to them was established.

### Replay

Use Linux, g++ with C++17, Python 3 and libz3.so.4. Keep assertions enabled. Sources match Study 34 at release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1. The tests bypass Python and certification. No release code changed.

```sh
sha256sum -c SHA256SUMS
python3 -IB prove.py
bash bounded.sh
bash controls.sh
python3 -IB instrument.py
```

Compare stdout with proof.log, bounded.log, controls.log and panel.log respectively. Study 36 addresses the call premises. The end-to-end Paper 07 implication remains open.
