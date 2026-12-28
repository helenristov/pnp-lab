# 10 · Sharp Gaps in the Model-Count Spectrum of Connected 3-CNF Formulas

**Helena Ristov** · Working paper pending independent review · 27 December 2026 · 12 pages

**[Read the PDF](LockLab-10-Sharp-Gaps.pdf)** · [LaTeX](LockLab-10-Sharp-Gaps.tex) · [Verification files](checks/) · [Download source and checks](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/10/LockLab-10-Source-and-Verification.zip)

A connected strict 3-CNF formula on nine variables can have 341 or 352 satisfying assignments, but no count in between. The paper proves a sharp gap for every $n \ge 8$ and classifies all formulas attaining the lower endpoint.

## Main result

For $n \ge 8$ occurring variables, put $t = 2^{n-5}$. Both $21t+5$ and $22t$ are attainable. No integer strictly between them is attainable. Each clause uses three distinct variables and the clause–variable incidence graph must be connected.

Up to the symmetries in Theorem 1, exactly two types attain the lower endpoint at eight variables. From nine variables onward there is one type. See [Paper 05](../05/) for the earlier result. The prior-art discussion in Section 12 leaves priority open.

## Reproduction

Extract the [full package](LockLab-10-Source-and-Verification.zip) or open this directory in a checkout. Run these commands from that directory on Linux with GNU C++20, coreutils and diffutils installed.

```sh
sha256sum -c SHA256SUMS
sh checks/replay.sh
```

The [replay script](checks/replay.sh) compiles both programs in temporary storage and compares their outputs with the archived transcripts.

- [Connected census](checks/extended.cpp) checks the gap and lower-endpoint classification for 8 through 12 variables.
- [Anchored census](checks/census.cpp) reproduces the nine-variable calculation from Paper 05.

Both checks passed in the release run. The programs use different searches with the same mathematical representation. These finite checks supplement the general proof. Independent scholarly review is pending.

To rebuild the paper, run `pdflatex -halt-on-error LockLab-10-Sharp-Gaps.tex` three times with a full TeX Live installation.

[All papers](../) · [LockLab](../../)
