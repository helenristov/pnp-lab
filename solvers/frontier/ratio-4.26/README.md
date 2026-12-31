# Random 3-SAT at ratio 4.26

**Experimental investigation · 30 December 2026 · Pending independent review**

[Read the eight-page report](LockLab-426-Diagnostic.pdf) · [Download the verification package](LockLab-426-Checks.zip) · [Corrected backdoor note](../BACKDOORS.md) · [Section 4](../../../README.md#three-sat-families)

**What does 4.26 mean?** Divide the number of clauses by the number of variables. For example, 426 clauses over 100 variables give a ratio of 4.26. Each clause in this sample has three distinct variables. The generator rounds the target clause count to an integer.

This density is near the [empirical transition in random 3-SAT](https://www.cs.ubc.ca/~hoos/Publ/sat2000-satlib.pdf#page=4), where the share of satisfiable formulas drops sharply. Among our 20 formulas with 250 variables and 1,065 clauses, 11 were SAT and nine were UNSAT. Density alone cannot tell you which answer a formula has.

## Why the search grew

Native-SCC reached more branches before it could rule them out. Across 20 inputs at each size, the total number of nodes grew 35.2× while elapsed time grew 34.35×. The time per node stayed close to 30 microseconds.

| Variables | All search nodes | Archived elapsed time | Time per node | Share of depth-eight nodes visited on UNSAT inputs |
|---:|---:|---:|---:|---:|
| 150 | 6,751 | 0.208 s | 30.77 µs | 44.6% |
| 250 | 237,369 | 7.134 s | 30.06 µs | 98.5% |

The last column compares visits with a full binary tree at depth eight, using only the eight and nine UNSAT cases respectively. Across nine sizes, the median Native-SCC node count fit an exponential curve with a doubling interval of 19.8 variables. The four Unified-SCC sizes did not clearly distinguish a power law from exponential growth. These fits describe finite samples.

## Which evidence supports each finding?

| Experiment | What was checked |
|---|---|
| 180 original inputs at 4.26 | Native-SCC and Z3 agreed on 98 SAT and 82 UNSAT decisions. Unified-SCC agreed on its 80 overlapping inputs. Direct Frontier returned UNKNOWN on all 180. |
| 720 related inputs | Changing the number of clauses preserved the same initial clause sequence for each seed. Extending 82 UNSAT inputs to ratio 5.0 reduced the node count for 81 and tied once. |
| [120 archived tree runs](reconciliation.csv) | The tree decided 107 and reached limits on 13. At 175 variables the 11 limits included one SAT case and ten UNSAT cases. |
| [725 benchmark inputs](../results/backdoors.csv) | Direct Frontier decided 433. The adaptive tree decided 723, adding 192 SAT and 98 UNSAT answers. This sample overlaps the original benchmark. |
| [40 fresh formulas](holdout.csv) | All were UNKNOWN for direct Frontier. The separate checker accepted all 25 assignments and 15 refutations from the tree. The [saved formulas and certificates](holdout.jsonl) cover five densities. |
| 664 small inputs | Five methods agreed with exhaustive truth tables on all 3,320 decisions. Three fixed target classes yielded 1,992 minimum sizes checked by subset enumeration. |

The experiments overlap. Their row counts should not be added together. Agreement with Z3 is an independent decision check. The saved Frontier certificates support a separate proof or assignment check.

**Timing caveat.** The [archived driver](../backdoor_scaling.py) starts a second traversal after a non-SAT first pass. The report profiles 60 trees with one traversal each and times checking separately. Original timing files are unchanged.

## Reproduce the checks

From the repository root, use CPython 3.12 with assertions enabled. These commands check the published files and the two archived comparisons without running a new search.

```sh
repo="$(pwd)"
study="$repo/solvers/frontier/ratio-4.26"
(cd "$study" && sha256sum -c SHA256SUMS)
python3 -B "$study/verify_answers.py" "$repo" "$study/holdout.jsonl"
python3 -B "$study/reconcile.py" "$repo"
```

To replay the two worked examples and test your own DIMACS files, extract the package in a temporary directory. The [input runner](audit_inputs.py) writes CSV and JSONL files in the current directory. The adaptive tree uses 64 leaves and a soft limit of 30 seconds. A limit can leave the result UNKNOWN.

```sh
work="$(mktemp -d)"
python3 -m zipfile -e "$study/LockLab-426-Checks.zip" "$work"
cd "$work/LockLab-426"
sha256sum -c SHA256SUMS
python3 -B check_results.py
python3 -B trace_examples.py "$repo"
python3 -B audit_inputs.py "$repo" examples/9516020.cnf examples/9516021.cnf
python3 -B verify_answers.py "$repo" user_audit.jsonl
```

For the complete replay, use the instructions in the extracted README and the [tested source revision](https://github.com/helenristov/pnp-lab/tree/caa478d539175534c24bafdbe6b9146cd3a6cc41). The archive includes the captures, 120-row comparison, raw depth counts, reconstruction scripts and report source. Historical scaling files did not contain hashes. The published hashes identify inputs regenerated from the documented seeds.

One preliminary Unified-SCC trace failed a status assertion because `replay.py` rewrote `unified.csv` in the same folder while `depth.py` was reading it. The trace read one row partly from each version of the file. The solver's answers were unaffected: overlapping runs in one folder reproduced the failure, while concurrent runs in separate folders all matched the archive. `depth.py` now reads its whole input before solving, and `replay.py` replaces its output in one step. Two complete traces agreed on all 692 depth records, and the final verdicts matched the archive and Z3. Only completed traces were used.
