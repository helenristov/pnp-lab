| Group | Family | Formulas | Baseline decided | Frontier decided | Frontier SAT / UNSAT | Without elimination | Main methods | Median frontier ms |
|---|---|---:|---:|---:|---:|---:|---|---:|
| LockLab benchmark | SATLIB | 2000 | 0 | 0 | 0 / 0 | 0 | - | 27.6 |
| LockLab benchmark | Parity | 80 | 0 | 80 | 40 / 40 | 80 | affine (XOR) 80 | 2.1 |
| LockLab benchmark | Mixed | 80 | 0 | 0 | 0 / 0 | 0 | - | 36.1 |
| Repository CNF files | all | 130 | 13 | 102 | 73 / 29 | 31 | bounded elimination 71, LockLab binary coverage 12, simplification 10 | 1.9 |
| Random 3-SAT, n=100 | ratio 0.5 | 40 | 0 | 40 | 40 / 0 | 40 | simplification 40 | 0.4 |
| Random 3-SAT, n=100 | ratio 1.0 | 40 | 0 | 40 | 40 / 0 | 40 | simplification 40 | 0.8 |
| Random 3-SAT, n=100 | ratio 2.0 | 40 | 0 | 0 | 0 / 0 | 0 | - | 19.2 |
| Random 3-SAT, n=100 | ratio 3.0 | 40 | 0 | 0 | 0 / 0 | 0 | - | 48.9 |
| Random 3-SAT, n=100 | ratio 3.5 | 40 | 0 | 0 | 0 / 0 | 0 | - | 71.3 |
| Random 3-SAT, n=100 | ratio 4.26 | 40 | 0 | 0 | 0 / 0 | 0 | - | 80.3 |
| Random 3-SAT, n=100 | ratio 5.0 | 40 | 0 | 0 | 0 / 0 | 0 | - | 84.4 |
| Generated families | hidden Horn, n=200, ratio 4 | 40 | 0 | 40 | 38 / 2 | 40 | renamable Horn 37, simplification 3 | 16.4 |
| Generated families | 3-XOR, n=150, density 0.6 | 40 | 0 | 40 | 40 / 0 | 40 | affine (XOR) 40 | 10.5 |
| Generated families | 3-XOR, n=150, density 0.95 | 40 | 0 | 40 | 10 / 30 | 40 | affine (XOR) 40 | 15.8 |
| Generated families | banded, n=200, ratio 3.0, band 8 | 40 | 0 | 40 | 34 / 6 | 0 | bounded elimination 40 | 110.0 |
| Generated families | banded, n=200, ratio 4.26, band 8 | 40 | 0 | 40 | 0 / 40 | 0 | bounded elimination 40 | 91.5 |
| Generated families | banded, n=200, ratio 4.26, band 14 | 40 | 0 | 40 | 0 / 40 | 0 | bounded elimination 40 | 171.6 |
| Generated families | mixture Horn + XOR + banded, n=180 | 40 | 1 | 40 | 8 / 32 | 1 | bounded elimination 32, affine (XOR)+bounded elimination+renamable Horn 4, affine (XOR)+bounded elimination 4 | 26.6 |
| Known hard | pigeonhole 5->4 | 1 | 0 | 1 | 0 / 1 | 0 | bounded elimination 1 | 6.2 |
| Known hard | pigeonhole 6->5 | 1 | 0 | 0 | 0 / 0 | 0 | - | 3.6 |
| Known hard | pigeonhole 7->6 | 1 | 0 | 0 | 0 / 0 | 0 | - | 6.2 |
| Known hard | pigeonhole 8->7 | 1 | 0 | 0 | 0 / 0 | 0 | - | 4.3 |
| Known hard | pigeonhole 9->8 | 1 | 0 | 0 | 0 / 0 | 0 | - | 6.8 |
