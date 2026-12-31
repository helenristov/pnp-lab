# Definitions and tree growth, random UNSAT 3-SAT at ratio 4.26

144 searches in 660 s. Unit propagation at each node; greedy search with up to 20 definitions and 64 proposals per step.

| Variables | Formulas | Median leaves, no definitions | Median leaves, flat | Median leaves, nested | Median ratio, flat ÷ none | Median ratio, nested ÷ none | Nested fewer / equal / more than flat | Median definitions used, flat / nested |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 40 | 12 | 16 | 11.5 | 12 | 0.77 | 0.75 | 1 / 9 / 2 | 1.5 / 1 |
| 60 | 12 | 41.5 | 31.5 | 28 | 0.73 | 0.70 | 6 / 3 / 3 | 1 / 2 |
| 80 | 12 | 78 | 64 | 66 | 0.75 | 0.79 | 2 / 4 / 6 | 2 / 1.5 |
| 100 | 12 | 178 | 135.5 | 138.5 | 0.73 | 0.70 | 9 / 1 / 2 | 1 / 2.5 |
| 120 | 12 | 349.5 | 270.5 | 265.5 | 0.80 | 0.82 | 6 / 5 / 1 | 1 / 2 |
| 140 | 12 | 844 | 636.5 | 628.5 | 0.69 | 0.68 | 7 / 2 / 3 | 2 / 3 |

| Median leaves | Doubles every | R² exponential |
|---|---:|---:|
| no definitions (40-140 variables) | 17.9 variables | 0.998 |
| flat definitions (40-140 variables) | 17.8 variables | 0.997 |
| nested definitions (40-140 variables) | 17.8 variables | 0.998 |
