# Shortest-clause versus frequency branching, random 3-SAT at ratio 4.26

280 trees in 591 s. Leaf limit 32,768, soft time limit 150 s, hard limit 240 s.

| Pipeline | Variables | Rule | SAT / UNSAT / limit | UNSAT: median leaves | SAT: median Frontier calls to first solution | Median seconds | log2 of the median leaf bound |
|---|---:|---|---:|---:|---:|---:|---:|
| full | 50 | frequency | 15 / 5 / 0 | 4 | 7 | 0.165 | - |
| full | 50 | shortest | 15 / 5 / 0 | 4 | 5 | 0.143 | 43.26 |
| full | 75 | frequency | 11 / 9 / 0 | 10 | 11 | 0.361 | - |
| full | 75 | shortest | 11 / 9 / 0 | 14 | 12 | 0.305 | 65.24 |
| full | 100 | frequency | 9 / 11 / 0 | 44 | 33 | 3.365 | - |
| full | 100 | shortest | 9 / 11 / 0 | 28 | 21 | 2.1935 | 87.22 |
| full | 125 | frequency | 11 / 9 / 0 | 108 | 95 | 12.131 | - |
| full | 125 | shortest | 11 / 9 / 0 | 67 | 24 | 3.979 | 109.2 |
| propagation | 50 | frequency | 15 / 5 / 0 | 175 | 184 | 0.2645 | - |
| propagation | 50 | shortest | 15 / 5 / 0 | 23 | 16 | 0.0405 | 43.26 |
| propagation | 75 | frequency | 11 / 9 / 0 | 1,035 | 926 | 3.421 | - |
| propagation | 75 | shortest | 11 / 9 / 0 | 96 | 57 | 0.245 | 65.24 |
| propagation | 100 | frequency | 9 / 3 / 8 | 5,273 | 5,188 | 94.696 | - |
| propagation | 100 | shortest | 9 / 11 / 0 | 274 | 166 | 0.947 | 87.22 |

| Pipeline | Variables | UNSAT formulas decided by both rules | Shortest rule used fewer / equal / more leaves | Median ratio of leaves, shortest ÷ frequency |
|---|---:|---:|---:|---:|
| full | 50 | 5 | 1 / 4 / 0 | 1.00 |
| full | 75 | 9 | 3 / 0 / 6 | 1.14 |
| full | 100 | 11 | 11 / 0 / 0 | 0.68 |
| full | 125 | 9 | 9 / 0 / 0 | 0.59 |
| propagation | 50 | 5 | 5 / 0 / 0 | 0.10 |
| propagation | 75 | 9 | 9 / 0 / 0 | 0.07 |
| propagation | 100 | 3 | 3 / 0 / 0 | 0.03 |

| UNSAT median leaves (sizes with no limit hits) | Doubles every | R² exponential |
|---|---:|---:|
| full pipeline, frequency rule (50–125) | 15.2 variables | 0.990 |
| full pipeline, shortest rule (50–125) | 18.9 variables | 0.985 |
| propagation pipeline, shortest rule (50–100) | 14.0 variables | 0.992 |
