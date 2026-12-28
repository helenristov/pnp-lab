# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

**If checking a combination is easy, why can finding one be so hard?**

LockLab explores that question through Boolean satisfiability (SAT). Try a lock in your browser, run the solvers, or inspect the proofs behind their answers.

[Try the interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Run the solvers](#run-the-solvers) · [Research papers](research-papers/) · [Research notes](#research-notes)

<a name="research"></a>
<a name="key-findings"></a>
<a name="research-achievements"></a>
<a name="flagship-guarantees"></a>
<a name="benchmark-results"></a>
<a name="2-solver-benchmark-results"></a>

## Selected results

| Question | What LockLab found |
|---|---|
| When can the solvers skip branching? | Both solvers decide 2-SAT in polynomial time. The same guarantee applies to 3-SAT inputs when the solver certifies an equivalent 2-SAT formula. [Paper 06](research-papers/06/) |
| How much can model repair help? | On one 126-variable example with no pure literals, both solvers went from **131,075 search nodes to 1** with repair enabled. [Paper 08](research-papers/08/) |
| Can others check an UNSAT answer? | Two checkers verified proofs from a modified Native build for **1,025 of 1,025** SATLIB and mixed cases. On a separate parity set, 20 of 40 cases timed out. [Paper 11](research-papers/11/) |

<a name="research-papers"></a>

## Latest working papers

These papers are pending independent review. Each link includes the manuscript and supporting material.

- **[12 · Lower bounds for propagation redundancy](research-papers/12/)** — An exponential proof-length bound for random 4-regular 3-XOR when proofs keep every input clause, introduce no variables and use only narrow non-RUP propagation-redundant clauses.
- **[11 · Checkable certificates for a repair-based SAT engine](research-papers/11/)** — How Native records its reasoning in a proof that an external checker can replay.
- **[10 · Sharp gaps in model counts](research-papers/10/)** — A connected strict 3-CNF on nine variables can have 341 or 352 solutions, but no count in between.

[All working papers](research-papers/) · [Verification scripts and data for Papers 11–12](research-notes/repair-proofs/)

<a name="solver-guide"></a>
<a name="flagship-solvers"></a>
<a name="run"></a>
<a name="reproduce-the-work"></a>

## Run the solvers

**Unified-SCC** and **Native-SCC** first try to solve the formula using strongly connected components. If certification fails, they switch to general search. The fallback engines support up to 128 variables for Unified and 256 for Native.

Try both with Python 3. These examples require no C++ build. The first returns a satisfying assignment. The second returns two implication paths that prove a contradiction.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/forced.cnf
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/connected-w7-k16.cnf --json
```

<a name="earlier-solvers--research-and-development-history"></a>
<a name="solver-timings"></a>

[Solver guide](solvers/scc/) · [Build and benchmark instructions](RUNNING.md) · [Earlier solvers](https://github.com/helenristov/pnp-lab/blob/4dedc510a3380f984bbfb0d4cc2daf0a62abf9b1/README.md#earlier-solvers--research-and-development-history)

<a name="research-references"></a>

## Research notes

**[Note 47 · One easy family with three restricted costs](research-notes/LockLab-Note-47.pdf)** builds on [Paper 04](research-papers/04/). Setting every variable to one solves each formula immediately. The note examines why a forced value can still require an exponentially long resolution proof. Pending independent review. [LaTeX](research-notes/LockLab-Note-47.tex) · [Source](research-notes/LockLab-Note-47-Source.zip)

[All research notes](research-notes/README.md) · [Evidence and open claims](research-notes/REVIEW.md) · [Research supplements](research-supplements/)

<a name="interactive-research"></a>

## Explore the verification work

[Walk through a branch](https://helenristov.github.io/pnp-lab/branch-walkthrough.html) or [follow a learned equation](https://helenristov.github.io/pnp-lab/equation-branches.html) to see what happens during search. The [Paper 09 audit](research-papers/09/studies/S42/LockLab-09-Study-42.pdf) explains which parts of the production implementation still need proof.

[Interactive research hub](https://helenristov.github.io/pnp-lab/) · [Roadmap](ROADMAP.md) · [Previous detailed README](https://github.com/helenristov/pnp-lab/blob/4dedc510a3380f984bbfb0d4cc2daf0a62abf9b1/README.md)
