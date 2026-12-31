# Frontier · Mixed at 144 variables

**31 December 2026 · Working study pending independent review**

[Report (PDF)](LockLab-Mixed-144.pdf) · [Verification package (ZIP)](LockLab-Mixed-144-Checks.zip) · [20 trial results](LockLab-Mixed-144.csv) · [All 220 results](combined-220.csv) · [Extra clauses](support-144.csv) · [Checksums](SHA256SUMS)

**220/220 Mixed formulas now have verified answers.** The [published depth study](../mixed-depth/) certified 200 inputs and recorded 20 pre-search declines. An experimental configuration of the same bounded backdoor certified those final 20. The [released solver](../bounded_mixed.py) is unchanged.

| Source of evidence | Variables | SAT | UNSAT | Verified |
|---|---:|---:|---:|---:|
| Published depth study | 24–132 | 105 | 95 | 200 |
| Experimental budget | 144 | 9 | 11 | 20 |
| **Combined** | **24–144** | **114** | **106** | **220** |

The [combined CSV](combined-220.csv) preserves the published result for each input alongside the source of the final verdict. Only the first 80 records overlap the 2,855-record benchmark. Its direct Frontier count remains 625.

## What changed at 144 variables?

Each formula contains 384 parity clauses and 252 extra clauses. Its parity graph has 144 edges and 96 vertices. A spanning tree uses 95 edges, leaving 49 free edge variables.

| Procedure | Quantity tested | Measured | Limit | Decisions |
|---|---|---:|---:|---:|
| [Direct method 10](../PARITY-PLUS.md) | Projected rank | 49 | 32 | 0/20 |
| [Released bounded backdoor](../bounded_mixed.py) | Full graph dimension | 49 | 48 | 0/20 |
| Experimental backdoor | Full graph dimension | 49 | 49 | 20/20 |

We chose the factor of two after seeing the input sizes. The trial copy changes the admission comparison and the corresponding assertion. Graph recognition, variable order, propagation and proof generation are unchanged. Neither released route certified these 20 formulas.

The deepest visited path ranged from 20 to 30 decisions, with a median of 27. The median number of leaves was 42,113 and the maximum was 112,845. These measurements describe the visited paths. The pre-search rule checks all 49 free variables.

## Polynomial guarantee

Let $N$ be the canonical DIMACS bit length and $d$ the number of non-tree edges. A recognized graph passes the released rule when $2^d \leq N^3$. The trial uses $2^d \leq 2N^3$, allowing one more independent variable. Once the non-tree edges are fixed, unit propagation resolves the tree or finds a contradiction. The search has at most $2^d$ leaves, with polynomial work per node.

For the [Mixed generator](../../../benchmarks/cases.py#L50-L90), $d=n/3+1$. Page 3 of the [report](LockLab-Mixed-144.pdf) shows that every allowed 144-variable draw exceeds the original graph budget. Even the trial budget excludes all draws from 156 variables onward in this sequence of sizes. That finding concerns admission by the two graph rules. It gives no lower bound on actual solving time.

## Why unrestricted Mixed is different

The unrestricted mathematical family includes every choice permitted by the sampling rules at arbitrarily large sizes. The parity equations allow any setting of the non-tree edges. Each setting extends uniquely through the tree because the vertex charges have even total parity. The extra clauses can therefore express arbitrary three-distinct-variable SAT constraints on the free edges. As the graph grows, repeated clauses can fill unused slots without changing satisfiability.

The construction preserves satisfiability in both directions and has polynomial size. Since [3-SAT on three distinct variables per clause is NP-complete](https://arxiv.org/abs/1912.08032), a deterministic polynomial-time decision guarantee for **every permitted Mixed formula would imply P = NP**. The proof on page 2 concerns worst-case inputs. It makes no prediction about the difficulty of typical random draws.

In the 20 actual samples the extra clauses touched 141–144 variables. Only 7–14 of the 252 extra clauses per sample used non-tree edges exclusively under Frontier’s chosen spanning tree. [Inspect the counts](support-144.csv).

## Reproduce the checks

The two archives cover different parts of the same study. Use Linux or WSL, Python 3.12 with assertions enabled and a C compiler named `cc`. Run the commands inside each extracted package.

**First 200 decisions** · Download the [published depth package](../mixed-depth/LockLab-Mixed-Depth-Checks.zip) and follow its [replay instructions](../mixed-depth/#reproduce-the-checks). That replay also checks the 20 original pre-search declines.

**Final 20 decisions** · Download the [144-variable verification package](LockLab-Mixed-144-Checks.zip), extract it and enter `LockLab-Mixed-144-Checks`.

```sh
sha256sum -c SHA256SUMS
python3 -B direct.py
python3 -B projection.py
python3 -B -c 'import run; print(len(run.frozen()), "published declines and trial admissions")'
python3 -B support.py
python3 -B replay.py --workers 4
python3 -B audit.py
```

The replay checks all 220 input identities. It checks each new SAT assignment directly against all 636 clauses. A separate replay of SAT traversal counts reuses Frontier’s unit propagator. An independent checker verifies the 11 UNSAT trees, covering 1,313,979 lines. DRAT-trim checks each refutation in forward RUP-only mode. The evidence checker also rejects one damaged certificate per input.

The package includes all 20 new certificates, the trial and released code, the earlier ledger, the verification scripts and the report source. To repeat the longer generation run and compare the evidence byte for byte after decompression, run `python3 -B run.py --workers 4`.
