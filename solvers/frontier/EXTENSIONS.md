# Extended backdoors: branching on defined variables

**Design note and first measurements · December 2026 · experimental**

Every refutation Frontier's tree returns is a resolution proof, so on random unsatisfiable 3-SAT it needs exponentially many leaves whatever its branching rule ([BACKDOORS.md](BACKDOORS.md#a-lower-bound-for-every-branching-rule)). Extended resolution escapes that bound by naming new formulas with fresh variables. This note lets the tree branch on such named formulas, and measures whether definitions found by search change how the tree grows. The code is new and opt-in. Nothing in the pipeline, `backdoor.py` or `check.py` changes.

## Definitions

A **definition** introduces a fresh variable `x` for the conjunction of two literals `u` and `v`. It adds three clauses, `(¬x ∨ u)`, `(¬x ∨ v)` and `(x ∨ ¬u ∨ ¬v)`. With negation, conjunctions build every Boolean circuit.

- **Flat** definitions use only input literals, so each new variable is a conjunction of two input literals.
- **Nested** definitions may also use earlier definitions, so a new variable can stand for an arbitrary circuit over the input.

Every model of the input extends to exactly one model of the extended formula, so a refutation of the extension refutes the input. [`extension.py`](extension.py) checks that each definition uses only earlier variables, then checks the answer against the extension with the unchanged `check.py`. A refutation of the extension, converted by [`resolution.py`](resolution.py), is an extended resolution refutation of the input.

An **extended backdoor tree** is a list of definitions plus a decision tree over the input and defined variables, whose leaves unit propagation decides. If a family had trees of polynomial size over polynomially many definitions, and the definitions could be found in polynomial time, the family would be decided in polynomial time with checkable certificates.

`extended_tree(n, rows, defs)` builds such a tree. At each node it propagates both values of each candidate: the six input variables most frequent in shortest unsatisfied clauses, and every open defined variable. It takes a side that fails at once, and otherwise the candidate with the largest product of newly assigned variables on its two sides. `search_definitions` adds definitions greedily. Each step proposes definitions drawn from the formula's clauses, 64 per step in the measurements below. It keeps the one that most reduces the complete tree's leaves, and stops when no proposal helps.

## Flat definitions cannot make the tree polynomial

**Proposition.** Suppose each defined variable stands for a conjunction of at most `k` input literals. If `check.py` accepts a refutation of the extension with `L` lemmas, the input has a refutation in `Res(k)`, resolution over `k`-DNFs, with `O(n′L + k|D|)` lines, where `n′` counts the input and defined variables and `|D|` the definitions.

**Proof.** Step 1 of the [tree lower bound](BACKDOORS.md#a-lower-bound-for-every-branching-rule) turns the certificate into a resolution refutation of the extension with at most `n′L` derived clauses. Substitute each defined variable by its conjunction `T` and its negation by the clause `¬T`. Input clauses are unchanged, and definition clauses become tautologies that `Res(k)` derives in `O(k)` lines. A resolution step on a defined variable becomes the `Res(k)` cut between `A ∨ T` and `B ∨ ¬T`, and a step on an input variable stays a resolution step. ∎

Exponential lower bounds for `Res(k)` on random 3-CNF with a linear number of clauses are known for `k` up to about `√(log n / log log n)` (Alekhnovich 2011), and up to `O(√log n)` (Sofronova and Sokolov 2025). A tree over polynomially many flat definitions has at most twice as many lemmas as leaves. So on those formulas it still needs exponentially many leaves, at large enough constant ratios and with probability tending to 1. Flat definitions in the experiment have `k = 2`.

**Nested definitions are not covered.** With negations of earlier definitions, a defined variable is no longer a conjunction, and the certificates are general extended resolution. Extended resolution is equivalent to extended Frege, for which no superpolynomial lower bound is known on any family. No known theorem rules out a nested-definition tree of polynomial size for random 3-SAT. Feige's hypothesis predicts that no polynomial-time procedure finds one.

## Measurements

[`extension_measure.py`](extension_measure.py) took the first 12 seeds at each size whose formula the plain tree refutes, random 3-SAT at ratio 4.26 from 40 to 140 variables. For each formula it ran the flat and the nested search from the same seed, with up to 20 steps of 64 proposals, 144 searches in 11 minutes. Every final tree passed `check_extended`. [Summary](results/extension-search-summary.md) · [Per formula](results/extension-search.csv)

| Variables | Median leaves: none / flat / nested | Median ratio to none: flat / nested | Nested smaller / equal / larger than flat |
|---:|---:|---:|---:|
| 40 | 16 / 11.5 / 12 | 0.77 / 0.75 | 1 / 9 / 2 |
| 60 | 41.5 / 31.5 / 28 | 0.73 / 0.70 | 6 / 3 / 3 |
| 80 | 78 / 64 / 66 | 0.75 / 0.79 | 2 / 4 / 6 |
| 100 | 178 / 135.5 / 138.5 | 0.73 / 0.70 | 9 / 1 / 2 |
| 120 | 349.5 / 270.5 / 265.5 | 0.80 / 0.82 | 6 / 5 / 1 |
| 140 | 844 / 636.5 / 628.5 | 0.69 / 0.68 | 7 / 2 / 3 |

- **A constant factor, not a new rate.** Definitions removed about a quarter of the leaves at every size. The median ratios ran from 0.68 to 0.82, with no trend in the number of variables. Median leaves doubled every 17.9 variables without definitions and every 17.8 with flat or with nested definitions, each fit with R² of at least 0.997.
- **Nested definitions did slightly better than flat ones, but grew at the same rate.** Over the 72 paired formulas, the nested search found a smaller tree on 31, an equal one on 24 and a larger one on 17. In 34 of the 72 searches it kept a definition built on another definition. The final tree branched on a definition in 66 of 72 cases in each mode.
- **The searches kept few definitions.** The median was 1 to 3 definitions and the most was 8. A first run with a quarter of the proposals and at most 12 steps gave the same slope, 18.3 variables per doubling, with smaller savings, median ratios 0.74 to 0.97.

**What this shows.** On this family, definitions found by local search act like a better branching heuristic. They save a constant fraction of the tree and leave its exponential rate where it was. For flat definitions the proposition above requires this asymptotically.

**What it does not show.** It does not show that nested definitions are useless. The search proposes small circuits taken from single clauses and keeps greedy improvements. Known short extended resolution proofs instead use definitions with a global meaning, such as Cook's (1976) definitions for the pigeonhole principle, which rewrite `n` pigeons as `n − 1`. A random local search is unlikely to find those.

**Calibration on the pigeonhole principle.** The pigeonhole principle is a fair test, because short extended proofs are known to exist there, and the search failed it. With `h` holes the plain tree had exactly `h!` leaves, 2 to 720 for 2 to 6 holes. Given Cook's definitions directly, the tree grew instead, to 173 leaves at 5 holes and 1,317 at 6. Cook's proof derives each level's clauses once and reuses them, and a decision tree reuses nothing across branches. The search cut the 6-hole tree from 720 leaves only to 708. Kissat, which does reuse learned clauses, needed 0.4 to 1.3 times as many conflicts with Cook's definitions as without them, and ran past 2 minutes from 12 holes either way. Neither search exploits definitions known to give short proofs, so the result on random 3-SAT says nothing about the power of extended resolution. The scripts for this check are not in the repository.

## Running it

```sh
python3 solvers/frontier/tests/test_extension.py     # brute-force soundness checks
python3 solvers/frontier/extension_measure.py        # overwrites results/extension-search*
```
