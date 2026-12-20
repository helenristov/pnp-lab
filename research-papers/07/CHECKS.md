# Paper 07 · Verification guide

**Formal verification of Unified-SCC and Native-SCC**  
Helena Ristov · 20 December 2026 · Working paper pending independent review

[Read the paper](LockLab-07-Formal-Verification.pdf) · [Edit the LaTeX](LockLab-07-Formal-Verification.tex) · [Read the final Coq proof](LockLab07Execution/Bridge.v) · [Inspect the decision counts](checks/combined.json)

## What is proved?

Theorem 1 gives a mathematical proof for the specified procedures under the input and execution conditions in Section 2. Theorem 2 covers finite executions admitted by the operational model that return UNSAT following a normal certificate decline. It excludes every model of the original signed input on those executions.

The main open implication is on page 20. Proving that every corresponding return of the deployed Python and optimized C++ code admits such a modeled execution still requires a simulation of the real runtime. Neither the tests nor the proof of Theorem 2 discharges that obligation. No polynomial bound for arbitrary 3-SAT is claimed.

## How to review the results

Start with Sections 1, 17 and 20 for the claim and its limits. For the proof, follow the map below. Search for the indicated names in the [combined Coq file](LockLab07Execution/LockLab07Execution.v). Some names occur in several modules. The exact line and module of each declaration appear in the [declaration index](proof-index.md).

| Paper sections | Question to check | Evidence |
| --- | --- | --- |
| 2–4 | When may a binary candidate decide the original input? Does the rewrite preserve witnesses? | Lemmas 1–3 and the modules `GraphProof`, `TraversalRefinement`, `NativeRewrite` and `RewriteRef` |
| 5–7 | Can a propagation, equation or pair trial discard a feasible assignment? | Lemmas 4–7 and the modules `ExtractBridge`, `ReduceLink`, `ExtendLink` and `PairLink` |
| 8–9 | Why does each accepted repair retain at least one solution on a satisfiable input? | Lemma 8, `LockLabRepair.guarded_images`, `NegativeRepair.try_preserves` and `RepairBridge.commits` |
| 10–13 | Why do the specified procedures terminate? What hypotheses does the evaluator need? | Lemmas 9–10, Theorem 1, Proposition 1 and `LockLabControl.full_solve_under_contracts` |
| 14–15 | Why does a rejected first child preserve the equations used by its sibling? | `NegativeSearch.sibling_isolation`, `NegativeSearch.reject_empty`, `StackBridge.refines_with` and `SolveBridge.from_entry` |
| 16–17 | Which input reached the engine and how does rejection transfer to the original formula? | `LoaderBridge.every_unsat`, `ExecutionBridge.projected` and `ExecutionBridge.no_false_unsat` |
| 18 | How were the 9,438 public decisions checked? | [Primary calls](checks/observations.csv), [additional calls](checks/branches.csv) and [instrumented repeat](checks/ubsan.log) |
| 19 | What did the source comparisons and real process observations cover? | [Source report](LockLab07Execution/results/source.json) and [observations](LockLab07Execution/results/observe/observations.json) |
| 20–22 | Which questions remain, which results are prior work and what is the exact revision? | Open implication, references, checksums and replay guide |

## Check the files and build the paper

From a repository checkout start in `research-papers/07/`. For the [original review package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/07/LockLab-07-Review-Package.zip), extract the ZIP and start in `LockLab07/`. Use a fresh directory for each replay. The original Paper 06 source archive is included in both layouts. Leave it zipped.

The ZIP preserves the files prepared for review. In that snapshot, “Unpublished verification supplement” records the status before posting, and the old Section 8 reference in the checks guide corresponds to Section 18 of this paper. The repository has updated navigation, status labels and manifests. The paper, proofs, scripts and recorded results are identical in both copies. Use the checksums supplied with the copy you are checking.

```sh
sha256sum -c SHA256SUMS
(cd LockLab07Execution && sha256sum -c SHA256SUMS)
(cd checks && sha256sum -c SHA256SUMS)
```

The manuscript is standalone. For a fresh build with pdfLaTeX, Latin Modern and the standard LaTeX packages listed in the preamble, use a separate output folder to keep the supplied PDF intact.

```sh
mkdir build
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build LockLab-07-Formal-Verification.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build LockLab-07-Formal-Verification.tex
```

## Replay the formal verification

The [proof log](LockLab07Execution/results/coq.log) and [summary](LockLab07Execution/results/coq.json) are available to read offline. Each of the 257 dependency reports was closed under the global context. The explicit hypotheses of the individual theorems still apply. The 361 lemmas, 142 theorems and one corollary are declarations in a single compilation unit. Do not compile the fragments separately.

The pinned jsCoq replay uses Node.js 24.24.0, jsCoq 0.17.1 and Python 3.12.16. Installing the pinned npm dependencies requires access to the package registry or a populated cache. The replay driver sets a 6,400 MiB Node heap ceiling and a 4,096 KiB stack. Allow additional memory for the host. The proof replay works without any solver build.

```sh
(
  set -eu
  cd LockLab07Execution
  npm ci --prefix tools --ignore-scripts --no-audit --no-fund
  python3 -IBS replay.py --mode coq --coq tools/node_modules/.bin/jscoq --out proof-only
  diff results/coq.json proof-only/coq.json
)
```

## Replay the implementation checks

These steps compile and execute the pinned solver code. Use a suitable unprivileged Linux environment with a writable temporary directory supporting shared libraries. The recorded run used Linux x86-64, CPython 3.12.16 with development headers, GCC and g++ 14.2.0, and shared libz3.so.4 version 4.13.3.0. Compiler dumps and bytecode are version dependent. The sanitizer pass also needs GCC's undefined behavior sanitizer.

```sh
(
  set -eu
  cd LockLab07Execution
  python3 -IBS replay.py --mode source --source ../LockLab-Repair-Verification-Source.zip --out source-only
  diff results/source.json source-only/source.json
)
```

The primary and supplementary panels use the same source archive. Repeated fixtures across configurations count as separate calls. All 9,110 returned keys were checked against the original rows. Of 328 negative decisions, 274 followed a decline. The instrumented repeat adds no calls to the reported total.

```sh
(
  set -eu
  mkdir checks/rerun
  cd checks/rerun
  python3 -IBS ../check.py ../../LockLab-Repair-Verification-Source.zip
  python3 -IBS ../branch_check.py ../../LockLab-Repair-Verification-Source.zip
  python3 -IBS ../report.py > combined.json
  cmp combined.json ../combined.json
  cmp observations.csv ../observations.csv
  cmp branches.csv ../branches.csv
  cp ../check.py .
  sh ../check-ubsan.sh ../../LockLab-Repair-Verification-Source.zip
)
```

For detailed assumptions and environment notes see the [execution supplement](LockLab07Execution/README.md) and [decision checks](checks/README.md).
