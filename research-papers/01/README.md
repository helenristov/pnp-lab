# Residual rank thresholds for disjoint at-most-one constraints

**Helena Ristov** · LockLab working paper 01 · 18 December 2026 · 11 pages

**[Read the paper (PDF)](LockLab-Residual-Rank-Thresholds.pdf)** · [Download PDF](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/01/LockLab-Residual-Rank-Thresholds.pdf) · [LaTeX](LockLab-Residual-Rank-Thresholds.tex) · [Source and verification package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/01/LockLab-Residual-Rank-Thresholds-Source.zip)

## When does one more fixed bit change the answer?

Imagine ten blocks of 102 switches. Each block may have at most one switch on. Four more switches are unrestricted. Each fixed switch is a *pin*. A query asks whether the remaining switches can be set consistently with those pins.

A representation can use up to 1,024 fixed affine pieces. The **residual rank** of one piece counts how many independent bits reach its predicate. The paper asks how small the largest of those ranks can be while still answering every allowed query correctly.

| Bits a query can fix | Minimum residual rank |
| ---: | ---: |
| 10–101 | 500 |
| 102–107 | 501 |
| **108** | **501 or 502 · open** |
| 109 | 502 |
| 110 | 503 |
| 111–203 | 505 |

At 110 pins, a query can empty one block and choose positions in eight others. At 111, it can specify all nine. **The minimum rank jumps from 503 to 505.** Theorem 1 gives the corresponding thresholds for every even block size $r \ge 102$, leaving $r+6$ open.

These bounds concern the representation of answers to partial assignments. They give no lower bound on SAT decision time. The paper includes an AI assistance disclosure and awaits independent review.

## Supporting notes

| Note | Role in the paper |
| --- | --- |
| [42](../../research-notes/LockLab-Note-42.pdf) | Proves the first rank increase when a query can empty a block. |
| [44](../../research-notes/LockLab-Note-44.pdf) | Compares rank, storage and the number of complete assignments needed to answer queries. |
| [45](../../research-notes/LockLab-Note-45.pdf) | Derives the thresholds for blocks of 102 bits. Section 5 of the paper revises the edge assignment used here. |
| [46](../../research-notes/LockLab-Note-46.pdf) | Tests candidate constructions at 108 pins and derives a weighted covering question. |

## Check the calculations

Run the following commands from this folder with Python 3.10 or later. [The verifier](verify.py) uses only the standard library. The comparison should produce no differences from the [recorded output](verified.txt).

```sh
python3 -B verify.py > reproduced.txt
diff -u verified.txt reproduced.txt
```

Appendix A explains how exact rational bounds on 62,448 rectangles cover the continuous parameter range. The program also checks the constructions. The proof explains why those checks suffice for the stated bounds.

To typeset the paper, upload the [source ZIP](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/01/LockLab-Residual-Rank-Thresholds-Source.zip) to Overleaf or run `pdflatex LockLab-Residual-Rank-Thresholds.tex` twice. The bibliography is included in the TeX file.

## Suggested citation

Ristov, Helena. “Residual rank thresholds for disjoint at-most-one constraints.” *LockLab Working Paper 01*, 18 December 2026. <https://github.com/helenristov/pnp-lab/tree/main/research-papers/01>

[All research papers](../) · [All research notes](../../research-notes/README.md) · [Checksums](SHA256SUMS) · [LockLab](../../README.md)
