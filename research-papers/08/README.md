# When model repair reduces search

**Pure and mixed-sign repairs in Unified-SCC and Native-SCC**

Helena Ristov · LockLab working paper 08 · 20 December 2026 · 10 pages

*Pending independent review*

**[Read the paper (PDF)](LockLab-08-Model-Repair-and-Search.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/08/LockLab-08-Model-Repair-and-Search.pdf) · [LaTeX](LockLab-08-Model-Repair-and-Search.tex) · [Full review package (ZIP)](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/08/LockLab-08-Review-Package.zip)

[Paper 07](../07/) asks when a solver can discard a branch safely. Paper 08 asks how much search that decision saves. The two studies use the same five-variable core. They differ in whether a variable occurs with only one sign, making it a *pure* target.

## Which repair made the difference?

On a connected, unsatisfiable formula with **126 variables and 861 distinct clauses**, both solvers recorded the following main search calls. Every variable occurs with both signs.

| Repair allowed | Unified-SCC | Native-SCC |
| --- | ---: | ---: |
| None | 131,075 | 131,075 |
| Pure variables only | 131,075 | 131,075 |
| First repair only | **3** | **3** |
| Standard policy | **1** | **1** |

The first repair sets a shared variable. A propagation check shows that this change cannot violate the only clause at risk. That commitment satisfies all 840 clauses in the growing blocks. The second repair removes the last split. Both solvers still do work within the root, including 34 probes and seven proof checks on this input.

[See the comparison on page 9](LockLab-08-Model-Repair-and-Search.pdf#page=9) · [Inspect the recorded runs](study-2/results.csv) · [Reproduce the tables](CHECKS.md)

## How the two studies fit together

| Study | Finding on the unsatisfiable family | Materials |
| --- | --- | --- |
| I · Pure targets | With repair disabled, both search trees have at least $2^k$ leaves for $k$ blocks. On the measured one-block input, pure repairs alone reduce each tree to three nodes. | [Study I](study-1/) · [Results](study-1/results.csv) |
| II · Mixed signs | With repair disabled or limited to pure targets, both policies visit exactly $4\cdot 2^k+3$ main nodes. One proof-backed repair leaves three. Standard repair leaves one. | [Study II](study-2/) · [Results](study-2/results.csv) |

**Scope.** The exponential comparison is specific to the negative examples and the two search policies. The second family contains a logically redundant clause. Its satisfiable companion has solutions with both settings of the shared variable. The paper bounds total work on both outcomes using scalable storage and exact arithmetic. These families leave the complexity of arbitrary 3-SAT open.

## Evidence

- [NoPure.v](study-2/NoPure.v) checks the core, repair map, block semantics and solution of the abstract recurrence. [Rank.v](study-2/Rank.v) checks the two Native ranking inequalities.
- The mathematical arguments connect the source policies to the recurrence and bound the full computation. The Coq results cover specific steps. General correspondence with compiled executions remains open.
- The packages contain **612 recorded calls** across solvers, backends, controls and repeat runs. Of these, 530 cover the two connected families. [Check both tables](check_tables.py) or [rebuild the experiments](CHECKS.md).

## Suggested citation

Ristov, Helena. “When model repair reduces search. Pure and mixed-sign repairs in Unified-SCC and Native-SCC.” *LockLab Working Paper 08*, 20 December 2026. Pending independent review. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/08>

[Paper 07 · Formal verification](../07/) · [All research papers](../) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
