# 14 · Robust exponential lower bounds for propagation redundancy with exceptional wide inferences

**Helena Ristov** · **Working paper pending independent review** · 30 December 2026 · 17 pages

[Paper PDF](LockLab-14.pdf) · [Adversarial audit PDF](LockLab-14-Audit.pdf) · [Full verification package](LockLab-14-Source-and-Checks.zip)

## Can a few wide clauses shorten a refutation?

[Paper 13](../13/) proposed an exponential lower bound when every non-RUP addition has sublinear width. Paper 14 asks what happens when some additions can be arbitrarily wide.

Width counts the literals in a clause. Let $n$ be the number of variables, $w$ the ordinary width limit, and $k$ the maximum number of non-RUP additions exceeding that limit. Repeated additions count separately.

| Result | Permitted exceptions |
|---|---|
| **Theorem 1 · Bounded** | For every sublinear width $w=o(n)$, any fixed number $k$ of exceptions is allowed. |
| **Corollary 12 · Growing** | The number $k=k(n)$ can grow when $5^k(w+k+2)=o(n)$. This is a sufficient condition. Its optimality is open. |

For example, the growing case covers $w=\lceil\sqrt n\rceil$ and $k=\lfloor 0.2\ln n\rfloor$. The number of wide steps can increase as the instances get larger.

## Scope of the claim

The paper studies random simple 4-regular 3-XOR systems with independent uniform right-hand sides. In both cases, the proposed lower bound is $2^{cn-o(n)}$ clause additions with probability tending to one, with the same positive constant $c$ as in Paper 13.

The refutation must retain all input clauses and use only original variables. Derived clauses can be deleted. Additions justified by reverse unit propagation (RUP) always have unrestricted width. The exception budget applies only to the other propagation-redundancy (PR) additions.

The result concerns proof length in this restricted system. It leaves unrestricted PR proof length open. Gaussian elimination decides the underlying parity systems in polynomial time.

## Review and reproduction

The [seven-page audit](LockLab-14-Audit.pdf) examines the lemmas, the growing-exception condition and its boundary cases. It was prepared alongside the manuscript. Independent review and assessment of originality remain outstanding.

- [Manuscript source](LockLab-14.tex) · [Audit source](LockLab-14-Audit.tex)
- [Verification script](checks14.py) · [Recorded output](checks14.txt) · [SHA-256 manifest](SHA256SUMS)

From this directory on Linux, verify the published files before rebuilding the PDFs. Compiler metadata may change the PDF hashes.

```sh
sha256sum -c SHA256SUMS
python3 checks14.py > replay.txt && diff -u checks14.txt replay.txt
latexmk -pdf LockLab-14.tex
latexmk -pdf LockLab-14-Audit.tex
```

Use Python 3.10 or newer with assertions enabled and a full TeX Live installation. The script uses only the standard library. The last digits of the floating-point constants may vary by platform. The finite checks cover forcing certificates, width thresholds, growth examples and resolution under restriction. They do not verify the asymptotic theorem mechanically.
