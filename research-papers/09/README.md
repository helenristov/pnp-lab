# 09 · From mathematical correctness to production execution

**Helena Ristov · Working paper pending independent review · 27 December 2026**

Partial verification of Unified-SCC and Native-SCC.

[Read the paper (PDF)](LockLab-09-Production-Correctness.pdf) · [LaTeX source](LockLab-09-Production-Correctness.tex) · **[Study reports and verification packages](LockLab-09-Source-Index.md)** · [SHA-256 checksums](SHA256SUMS)

## December revision · Studies 30–42

[Final audit](studies/S42/LockLab-09-Study-42.pdf) · [Termination and answer safety](studies/S41/LockLab-09-Study-41.pdf) · [Independent refutations](studies/S40B/LockLab-09-Study-40B.pdf)

[Study 30](studies/S30/LockLab-09-Study-30.pdf) explains why a search loop makes progress and when an empty ranking permits rejection. [Verification package](studies/S30/LockLab-09-Study-30.zip) · The Native panel used base source. Study 32 explains the generated build.

The revised paper gives a conditional termination proof and distinguishes verifying a single answer from verifying the execution that produced it. Of 20 broad production obligations, 15 have conditional support, four remain open and one exceeds the chosen runtime boundary. None is fully discharged at universal scope.

A 37-clause example required 1,769,471 records in one order and 26 in another. The prototype withheld the first answer at its default limit. Studies 40A and 40B include experimental code in their archives. This publication leaves the production wrappers unchanged.

## Findings and scope

- Conditional invariants for input capture, packed-row decoding, propagation, equation validity, saved branches, address bounds, storage ownership, sorting and cleanup.
- An admitted rejection for a signed four-clause family and a restricted Unified-64 route under explicit service contracts.
- An exact seven-word condition for restoration by the archived return instruction sequence, under the specified stack-pointer and memory premises.
- Three released Python snapshot improvements, with their original versions preserved and finite regression and paired performance evidence.

The missing implication remains open: every independently specified actual production execution returning UNSAT after certification declines must produce an admitted mathematical rejection. These studies do not prove universal production-code correctness or a polynomial-time bound for arbitrary 3-SAT.

## Release comparison

The [snapshot implementation release](https://github.com/helenristov/pnp-lab/commit/222b00ff18b47cd07c0dc854ee6000e4b4829fc1) is compared with the [preserved pre-snapshot version](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223). The [regression and performance record](../../solvers/scc/tests/snapshots/README.md) includes 786,432 binary decisions across the three configurations, 672 deliberately mutated public solve calls and 355 paired timing trials. No mismatches were reported in the named regression checks; 69 of 71 timing groups slowed.

[Regression log](../../solvers/scc/tests/snapshots/checks.txt) · [Timing summaries](../../solvers/scc/tests/snapshots/summary.csv) · [Raw trials](../../solvers/scc/tests/snapshots/trials.csv) · [Reproduction instructions](../../solvers/scc/tests/snapshots/README.md#replay)

## Historical supplements and interactive explanations

[Earlier Paper 09 manuscripts and supplementary evidence](../../research-supplements/#paper-09) · [Interactive research hub](https://helenristov.github.io/pnp-lab/) · [Proof register](https://helenristov.github.io/pnp-lab/proof-register.html) · [Branch walkthrough](https://helenristov.github.io/pnp-lab/branch-walkthrough.html) · [Equation lifecycle explorer](https://helenristov.github.io/pnp-lab/equation-branches.html). [Original HTML files for offline use](../../research-supplements/paper-09/). These historical materials cover earlier investigation stages; the revised paper covers Studies 01–42 including 40A and 40B. Pending independent review.

## Verification and reproduction

Each of the 44 entries in the [source index](LockLab-09-Source-Index.md) includes its report and original ZIP verification package. The cross-study proof-gap audit is also included; its larger verification archive is distributed as three lossless parts with [reconstruction instructions](audit/README.md). The packages retain their historical code, build identifiers, assumptions, and replay instructions. Later archives may embed earlier work. Verify integrity with `sha256sum -c SHA256SUMS` from this folder; extract each ZIP and follow its README. The historical formal checks are not newly replayed by this publication.

To compile the manuscript with a standard TeX Live installation:

```sh
pdflatex -interaction=nonstopmode -halt-on-error LockLab-09-Production-Correctness.tex
pdflatex -interaction=nonstopmode -halt-on-error LockLab-09-Production-Correctness.tex
```

See [Paper 07](../07/) for the prior modeled UNSAT soundness theorem and [Paper 08](../08/) for the restricted repair-family search bounds.
