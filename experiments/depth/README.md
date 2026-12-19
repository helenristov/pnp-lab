# Boolean Lock Lab · Note 12 · How deep is a safe turn?

[Read the eight-page note](../../research-notes/LockLab-Note-12.pdf) · [Detailed proof](proofs.md) · [Five earlier cases and 100 fresh cases](data/comparison.csv) · [Chain results](data/chains.csv) · [Standalone ZIP](../../downloads/Depth-Experiments.zip) · [Run from the repository root](../../RUNNING.md#run-the-depth-experiment)

**The answer depends on the proof rules.** A single turn can be safe because of a relationship among many dials. In Note 11, a solver establishes that relationship by following forced moves and trying both settings of a dial when needed. The worst-case minimum split depth grows linearly with the number of dials, even when the best possible target and branching choices are allowed. This says nothing about an algorithm allowed to combine parity equations directly. See [the proof model](proofs.md#1-the-quantity-being-bounded).

On a constructed 50-dial chain, the original rule needs 16 splits along its longest path and 131,071 nodes. A balanced proof needs five splits and 63 nodes. A separate algebraic procedure extracts and adds 32 parity equations with no binary splits. All three prove the same turn. The algebraic rule does real work and only handles particular structures.

## Try the example

From the repository root run `cd experiments/depth`, or open the `depth` folder from the standalone ZIP. Run these commands with CPython 3.12 and assertions enabled. On Windows use `py -3.12` for `python` if needed. The experiments run offline with the standard library.

```sh
python separator.py data/chain50.cnf --target 1 --cap 4
python separator.py data/chain50.cnf --target 1 --cap 5
python parity_proof.py data/chain50.cnf
python parity_proof.py data/shuffled50.cnf
```

The first command returns `UNKNOWN`. The second returns a checked depth-five proof using 63 nodes, after 191 recursive calls in discovery. The last two commands need no target. They certify both signs of dial 1 in the chain and dial 12 in the scrambled example. These are safety certificates. On these examples the construction separately establishes that both starting settings occur.

The scripts accept the supplied DIMACS subset with a single `p cnf n m` header and one strict three-literal clause per line ending in zero. Positive targets set a bit to 1, negative targets set it to 0. The tests are meant for small inputs, and search can grow exponentially. An arbitrary satisfiable lock may have no genuine one-dial repair.

## Reproduce and inspect

```sh
python check.py
python check.py --rerun --workers 4
```

The first command verifies the hashes of the baseline and comparison plan, enumerates the tiny controls, recomputes chain and algebra experiments, checks the saved certificates with the independent Note 11 verifier, and regenerates the main summary from the records. It also checks the post hoc hit counts against the original proof depths. It does not rerun all scans. The second command regenerates all data files, including the 105 complete comparisons, the 100 fresh semantic audits, and extra scans at depths 10 and 11. It compares them byte for byte in a temporary directory. Allow several minutes for this full check. Reduce workers where memory is limited.

A run using Python 3.12.16 and six workers reproduced all data files. The experiments include no solver timing claims. In the standalone ZIP, `sha256sum -c SHA256SUMS.txt` verifies the whole extracted package except the manifest itself.

### Planned comparison

Note 11 had five fresh misses. [Retrying a second pivot](retry.py) recovered all five at depth nine. Those cases informed the algorithm, so they are reported separately. The new study used [a fixed plan](protocol.md) and a separate seed for 100 unfiltered 80-dial, 320-clause formulas. The complete audit classified 89 as satisfiable. All 89 admitted a genuine turn. The 11 impossible locks count toward work and are excluded from eligible coverage.

| Scan | Genuine turn found | Search nodes | Candidate dials scored |
| --- | ---: | ---: | ---: |
| Original, depth 9 | 86 / 89 | 1,316,105 | 43,503,797 |
| Retry, depth 9 | 89 / 89 | 8,935,331 | 214,260,891 |
| Original, depth 10, post hoc | 88 / 89 | 1,829,705 | 58,732,713 |
| Original, depth 11, post hoc | 89 / 89 | 2,176,036 | 68,782,804 |

The fresh gains were on test-024, test-029 and test-055. The retry rule kept the depth limit fixed and visited 6.79 times as many nodes. [The later comparison](data/extra.csv) shows that increasing the depth cap on the original policy was less expensive here. Coverage means at least one two-sided safety proof anywhere in a complete scan. A scan can encounter satisfying branches before a certificate. The audit uses SAT queries and witnesses only after the scans. It can take exponential time. These data do not establish a general runtime improvement.

### What is included

- [Baseline](baseline/) contains copies of the Note 11 generator, solver, audit, certificate generator and verifier, plus the prior inputs and the five original evidence records. Source commit [f68c5d5](https://github.com/helenristov/pnp-lab/tree/f68c5d5b38adae2c586f5a1a007209d237255375/experiments/one-dial). The five records are selected unchanged from the holdout and larger evidence files.
- [Batch driver](batch.py), [second-pivot search](retry.py) and [later depth checks](extra.py) produce [per-lock comparisons](data/comparison.csv), [group totals](data/comparison.json), [raw search logs](data/runs.jsonl) and [fresh audit evidence](data/test-evidence.jsonl). Discovery receives the clauses and variable count. The audit determines which certificates describe genuine moves.
- [Constructors](locks12.py) implement chains and other matchings. [Clause connectivity](separator.py) chooses pivots from the variable graph. [Parity proof](parity_proof.py) extracts complete XOR triples, reduces them modulo two, and checks each selected row combination against the original clauses.
- [Checks](check.py) include [small exact optima](data/minimax.csv), [72 separator proofs](data/separators.csv), [120 shuffled constructions](data/shuffled.csv), [the 50-dial proof](data/example.json), negative controls for damaged proofs, and [test counts](data/checks.json). The scrambled constructions go up to 3,074 dials. They test algebraic detection, not the existence theorem for large cuts.
- [Paper source](../../research-notes/source/safe_turn_depth.py) uses the [shared font setup](../../research-notes/source/#note-12). The standalone ZIP includes its own renderer and checksum manifest. Neither the code examples nor the experiments need the typesetting tools.

### Data definitions

`old_best` is the least depth on any genuine turn under the original global policy, including diagnostic proofs beyond nine. `retry_best` is the minimum depth among genuine proofs returned at cap nine. A blank indicates that the corresponding value is unavailable. Neither column gives a universal optimum. `verified_targets` lists signed genuine retry successes. A zero-split proof is possible by propagation alone or when no clause is threatened. Counts include all targets and failed attempts. Satisfying paths can repeat one key.

A proof trace is a preorder list. A nonzero entry names a signed split. Its first child assumes that literal and its second assumes the opposite. Zero denotes a unit conflict. In `example.json` the parity witness is a bit mask over zero-based equation positions. Each equation lists its variables, right side and four one-based source clause IDs. In `chains.csv` empty baseline run columns above 16 blocks distinguish calculated values from executed runs. In `separators.csv` calls include work on components that were left out of the final proof.

## Research background

- [Note 11 · The 130 missed repairs](https://github.com/helenristov/pnp-lab/blob/f68c5d5b38adae2c586f5a1a007209d237255375/papers/The-130-Missed-Repairs.pdf) defines the earlier search and audit.
- [Ben-Sasson and Wigderson, Short Proofs Are Narrow (2001), §4.1](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf#page=8) connects expansion and resolution lower bounds for Tseitin contradictions.
- [Itsykson, Riazanov and Smirnov, Tight Bounds for Tseitin Formulas (2022)](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2022.6) relates graph treewidth to proof size in related systems.
- [Allender et al., Width-Parameterized SAT (2014)](https://theoryofcomputing.org/articles/v010a012/v010a012.pdf) gives context for recursive decomposition and width-sensitive SAT algorithms.
- [Soos and Bryant, Proof Generation for CDCL Solvers Using Gauss-Jordan Elimination (2023)](https://arxiv.org/abs/2304.04292) discusses reasoning with parity constraints in SAT solvers.

This is an exploratory research note prepared with ChatGPT. Its lower bound concerns the specified tree proof model. P versus NP remains open.
