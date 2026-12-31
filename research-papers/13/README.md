# 13 · Linear localization for propagation redundancy without new variables

**Helena Ristov** · **Working paper pending independent review** · 30 December 2026 · 11 pages

[Paper PDF](LockLab-13.pdf) · [Adversarial audit PDF](LockLab-13-Audit.pdf) · [Full verification package](LockLab-13-Source-and-Checks.zip)

## What changes from Paper 12?

[Paper 12](../12/) bounds the width of certain proof steps by approximately $(\ln n)/25-2$. Paper 13 proposes the same exponential lower bound for **every sublinear width schedule** $w(n)=o(n)$. This means that $w(n)/n$ tends to zero. Both $\sqrt n$ and $n/\ln n$ qualify.

Theorem 1 concerns random simple 4-regular 3-XOR systems with independent fair right-hand sides. With probability tending to one, the claimed lower bound is $2^{cn-o(n)}$ clause additions for a fixed $c>0$. The proof system retains all input clauses and introduces no new variables. The width limit applies to non-RUP propagation-redundancy additions. Reverse unit propagation (RUP) additions may have any width.

The key argument in Lemmas 8 and 9 bounds the union of selected local certificates and then counts equations within a constant distance of that union or the clause. This gives a bound linear in clause width. The result concerns refutation length. Gaussian elimination still decides these parity systems in polynomial time. Unrestricted PR proof length remains open in this work.

## Review and reproduction

The [four-page audit](LockLab-13-Audit.pdf) examines the proof obligations and includes a negative example. It was prepared alongside the manuscript. External review and assessment of novelty remain outstanding.

- [Manuscript source](LockLab-13.tex) · [Audit source](LockLab-13-Audit.tex)
- [Finite checks](checks.py) · [Recorded output](checks.txt) · [SHA-256 manifest](SHA256SUMS)

From this directory on Linux with Python 3.12 and TeX Live, run the following. Verify the published files before rebuilding the PDFs because compiler metadata can change their hashes.

```sh
sha256sum -c SHA256SUMS
python3 checks.py > replay.txt && diff -u checks.txt replay.txt
latexmk -pdf LockLab-13.tex
latexmk -pdf LockLab-13-Audit.tex
```

The finite checks cover witness completion, boundary inclusion, small support configurations and width rounding. They cannot establish the asymptotic theorem.
