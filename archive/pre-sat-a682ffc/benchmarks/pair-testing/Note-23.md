# LockLab 23 · When does pair testing pay for itself?

Benchmark report · 16 December 2026

**Keep Unified-256 as the general benchmark reference.** The experimental pair variant recovered 14 AIM cases relative to its matched control. On 80 fresh formulas it recovered zero additional cases and cost more overall. The clearest lesson is that a smaller search tree can still take longer to compute.

## Results

One CPU second per call, three shuffled rounds, eight configurations and 192 formulas. Completion requires a correct decision in every round. All 4,386 returned decisions agreed with the verified labels. The remaining 222 calls timed out. A timeout leaves the decision unresolved for that run.

| Configuration | AIM /72 | AIM 200 /24 | All SAT /126 | All UNSAT /66 | All /192 | PAR-2 ms |
|---|---:|---:|---:|---:|---:|---:|
| Original policy | 58 | 16 | 125 | 53 | 178 | 184.92 |
| Reduced probing | 57 | 15 | 125 | 52 | 177 | 196.22 |
| Signed scoring | 58 | 15 | 125 | 53 | 178 | 168.10 |
| Unified-256 | 57 | 15 | 125 | 52 | 177 | 177.11 |
| Pair control | 57 | 15 | 125 | 52 | 177 | 196.06 |
| Pair testing | **71** | **23** | **126** | **65** | **191** | **54.56** |
| MiniSat 2.2 | 72 | 24 | 126 | 66 | 192 | 29.81 |
| Glucose 4.2 | 72 | 24 | 126 | 66 | 192 | 60.22 |

PAR-2 averages CPU milliseconds over all calls, charging 2,000 ms per timeout. The overall ranking depends on the chosen mix. MiniSat and Glucose completed every case. The pair variant's lower overall PAR-2 than Glucose reflects the weight of the random 200-variable sample. On AIM alone, Glucose scored 0.84 ms and the pair variant 30.71 ms.

## What changed on AIM?

The 50- and 100-variable problems were used in the original pilot. Pair testing brought the matched control from 42 to 48 completions there. On the 24 larger cases, unseen by the old pair pilot but previously benchmarked by Unified-256, it recovered seven impossible cases and one solvable case. All seven newly resolved impossible cases were decided before ordinary search. The remaining impossible case, aim-200-1_6-no-3, timed out in all three trials and all three 10-second follow-up trials. The separate follow-up reran all 72 AIM cases with the pair variant and again completed 71.

The previous published-policy AIM study allowed 10 seconds and recorded 58/72 for Unified-256. The primary comparison here uses one second throughout. The matched control is the older reduced-probing policy with the parity bridge. Pair testing adds the archived root pass to that control. Unified-256 uses signed scoring and reduced probing. Comparing it directly with the pair variant changes multiple features.

## Performance away from AIM

Every configuration completed every case in each column. Times are the mean of the per-formula median CPU times in milliseconds.

| Configuration | SATLIB random 200 | Fresh graph coloring | Fresh sparse random |
|---|---:|---:|---:|
| Original policy | 162.77 | 3.74 | 13.87 |
| Reduced probing | 130.81 | 4.59 | 13.63 |
| Signed scoring | 82.94 | 3.82 | 14.35 |
| Unified-256 | **71.90** | 4.39 | 14.17 |
| Pair control | 132.16 | 4.67 | 13.69 |
| Pair testing | 129.55 | 62.66 | 16.62 |
| MiniSat 2.2 | 142.29 | 0.83 | 0.77 |
| Glucose 4.2 | 290.13 | 0.90 | 0.80 |

**Graph coloring.** Pair testing cut mean search splits from 20.93 to 8.73, yet increased total CPU time 13.4-fold. It finished 21 cases before ordinary search. The mean of the median preprocessing times was about 59.6 ms. The cost of finding those shortcuts dominated the result.

**Sparse random.** Both arms averaged 72.98 search splits. Pair testing lost all 40 paired timing comparisons. Low clause density alone did not predict a benefit.

**Random 200.** Unified-256 was fastest on average. The pair pass is inactive at this density. The difference between Unified-256 and the pair variant on this sample cannot be assigned to the pair pass.

## Evidence and limits

The starting point was [LockLab commit 53d7047](https://github.com/helenristov/pnp-lab/tree/53d70474a1f0e00425a65907896852d2a8555a44). The benchmark adapts the pilot's existing bit iteration to the four-word engine. The pass retains its original eligibility conditions, eight-sweep limit and 4,096-clause budget.

- [SATLIB AIM](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/AIM/descr.html) supplies all 72 cases. The pilot was designed after observing smaller AIM failures. This is retrospective evidence.
- [SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) UF200 and UUF200 supply a seeded sample of 20 cases each from the earlier benchmark.
- New cases use seed 231216 after sampling the archives. Forty graphs have 60 vertices and 129 distinct edges. Each vertex needs at least one color and adjacent vertices cannot share a color. Choosing one allowed color per vertex yields a valid coloring. The 180-variable encoding mixes binary and ternary clauses. Eighteen were solvable. Earlier work included other graph-coloring data, so this is a new sample of a familiar task.
- Forty fresh formulas have 200 variables and 400 independent random signed triples with distinct variables per triple. All were solvable. They give no evidence about sparse random UNSAT performance.

Each formula and round ran all methods in shuffled order on one pinned CPU, with up to eight simultaneous workers. Each call used a fresh process. Timing includes conversion, initialization, solving and model extraction. Independent grading, compilation and file I/O are excluded. Python and native wrapper overhead matters for submillisecond comparisons. SAT keys were checked against original clauses. Independent replay used RUP proofs for AIM and coloring and archived decision trees for the 20 UUF cases.

LockLab records preprocessing through entry into search, then recursive search including root probes and repairs. The internal CPU clock is coarse on this host. Zero can mean below resolution. Phase times omit wrapper and clause loading costs. Timed-out runs lack work counters. Failed search nodes include failed subtrees and are distinct from the conflict counts MiniSat and Glucose expose. External phase splits were unavailable. Compare counters within each solver family.

**Next validation.** Preserve these results as development evidence. Before another evaluation, freeze the variants, the formula mix, the time budget and the maximum acceptable slowdown. Include unseen sparse UNSAT cases from a different source. Report each family separately. These experiments establish neither a worst-case bound nor a result on P versus NP.

[Dataset guide, timings and verification](README.md)
