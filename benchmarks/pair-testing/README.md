# Pair testing and the cost of finding a shortcut

[Note 23 · Controlled comparison](../../research-notes/LockLab-Note-23.pdf) · [Note 24 · Public benchmarks](../../research-notes/LockLab-Note-24.pdf) · [Main benchmark section](../../README.md#2-solver-benchmark-results)

A solver can try two dial settings together before ordinary search. If those settings force a contradiction, every combination containing that pair is ruled out. This takes time. On AIM it rescued 14 cases. On a separate graph sample it eliminated most search decisions but increased total CPU time.

## What the inputs mean

A **SAT** lock has at least one working key. An **UNSAT** lock has none. A timeout means the solver reached its limit without deciding. The reference label is still known. With $n$ Boolean variables there are $2^n$ possible bit strings before applying the rules. An encoding may introduce extra dials, so distinct keys can represent the same solution.

### Random formulas and AIM

Clause density is $m/n$, where $m$ counts clauses and $n$ counts variables. A sample rule from the first synthetic sparse lock is $x_{175} \lor \neg x_{110} \lor x_{180}$. It requires dial 175 on, dial 110 off, or dial 180 on. Only the setting 010 on those three dials violates it.

| Note 23 input | Origin | Size | What it tests |
|---|---|---|---|
| [UF200 and UUF200](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html) | 20 SAT and 20 UNSAT sampled from the [earlier SATLIB archives](../unified-256/archives/) | 200 dials, 860 clauses, density 4.3 | Does the policy retain its speed on denser random formulas? |
| Sparse random | LockLab generated 40 formulas, all SAT | 200 dials, 400 clauses, density 2.0 | How much does extra analysis cost when many combinations may work? Each rule draws three distinct variables and independent random signs. |
| [AIM](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/AIM/descr.html) | All 72 SATLIB instances, 48 SAT and 24 UNSAT | 50, 100 or 200 dials, nominal density 1.6, 2.0, 3.4 or 6.0 | The generator separately constructs single-key and impossible locks. Only the two lower densities include impossible locks. |

An AIM lock and a sparse random lock can both have 200 dials and 400 written rules. The rules can rule out every key in one lock and leave working keys in the other. Density measures how many rules there are. It misses how they interact. Removing tautologies or repeated literals in AIM preserves solutions and can slightly change the input counts.

### Graph coloring

Imagine three available colors for a map. Adjacent regions must differ. Each vertex gets three Boolean dials. A triangle can use red, blue and green. Four mutually adjacent vertices cannot share only three colors.

In LockLab’s encoding, $A_R \lor A_B \lor A_G$ gives vertex A at least one color. For adjacent A and B, $\neg A_R \lor \neg B_R$ prevents both being red. Repeat for blue and green. A vertex may have several colors selected. Choosing any one of them preserves the edge constraints. A graph with $V$ vertices and $E$ edges therefore uses $3V$ variables and $V+3E$ clauses. The edge rules have two literals, so these are mixed-width formulas.

| Panel | Source and encoding | SAT | UNSAT |
|---|---|---:|---:|
| Note 23 synthetic | LockLab sampled 129 distinct edges among 60 vertices per graph. 180 variables and 447 clauses. The random and graph generators share Python seed 231216 after the UF/UUF draws. | 18 | 22 |
| Note 24 [Flat](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/GCP/descr.html) | Existing SATLIB encodings, used as supplied. Flat30-60, Flat50-115 and Flat75-180 contain 100, 999 and 100 formulas. The middle archive lacks index 73. | 1,199 | 0 |
| Note 24 [McKay](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) | Public [connected nine-vertex graphs](https://users.cecs.anu.edu.au/~bdm/data/graph9c.g6), encoded by LockLab. Each has 18 edges, 27 variables and 63 clauses. We checked the answers by exhaustive coloring. | 34 | 166 |

The smaller McKay panel holds size and density constant. The pair variant finished all 166 impossible graphs before ordinary search but took 2.30 times as long as its control on the solvable graphs. These small graphs do not settle performance on larger sparse 3-SAT.

### Other public UNSAT benchmarks in Note 24

| SATLIB archive | What makes the lock impossible or challenging | Cases |
|---|---|---:|
| [DUBOIS](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/DUBOIS/descr.html) | Generated contradictions. We used the 12 formulas that fit the 256-variable limit. The thirteenth needs 300 variables. | 12 |
| [PRET](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/PRET/descr.html) | Two-coloring constraints constructed to be inconsistent. We removed one extra terminal zero after the declared clauses. | 8 |
| [PHOLE](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/PHOLE/descr.html) | More pigeons than holes, with each pigeon requiring a hole and no sharing. We split long clauses into chains using fresh helper dials. All solvers saw the same conversion. | 5 |

## How to read and check the results

| Panel | Formula count | Configurations | Calls | Files |
|---|---:|---:|---:|---|
| Note 23 | 192 | 8 | 4,608 | [Scores](23-scores.csv) · [Timings](23-times.csv) |
| Note 24 SATLIB | 1,224 | 5 | 18,360 | [Scores](24-satlib-scores.csv) · [Timings](24-satlib-times.csv) |
| Note 24 McKay | 200 | 5 | 3,000 | [Scores](24-graphs-scores.csv) · [Timings](24-graphs-times.csv) · [Graph IDs](graphs.csv) |

The timing tables show three CPU measurements in microseconds separated by slashes. T denotes a timeout at one CPU second. A case counts only if all three rounds completed correctly. The label is the reference answer. Each score table’s all row covers only its own panel. The 40 random 200-variable cases overlap the earlier scaling study. The 10-second AIM follow-up is separate.

The columns improved, bridge_single, pairs, m22 and g42 represent Unified-256, the matched pair control, its pair-enabled variant, MiniSat 2.2 and Glucose 4.2. Note 23 also includes baseline (original policy), single (reduced probing) and signed (signed scoring). Only the matched control isolates the extra pair pass. The solver can skip that pass. Comparing the pair variant directly with Unified-256 also changes search policy.

From the repository root, run `python -B benchmarks/pair-testing/check.py` to recalculate completions, mean per-case medians and PAR-2 from the published times. PAR-2 averages all calls, charging two seconds for each timeout. The completed-only mean excludes missed cases. Compare it across methods only when the completed sets match. Work counters in the scores are solver-specific. Missing counters are unavailable.

This release provides reports, scores and timing data for checking the arithmetic. The checker does not rerun solvers or replay certificates. The public solver is unchanged.
