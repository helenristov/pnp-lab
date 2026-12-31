# 15 · Exponential lower bounds for propagation redundancy without new variables on random 3-XOR

**Helena Ristov** · **Working paper pending independent review** · 30 December 2026 · 19 pages

[Paper PDF](LockLab-15.pdf) · [Adversarial audit PDF](LockLab-15-Audit.pdf) · [Full verification package](https://github.com/helenristov/pnp-lab/raw/refs/heads/main/research-papers/15/LockLab-15-Source-and-Checks.zip)

## Can arbitrarily wide clauses make the proof short?

Gaussian elimination can show that a parity system has no solution by identifying equations that add up to $0=1$. How many steps would it take to prove the same contradiction using propagation redundancy without new variables (PR⁻)?

Paper 15 proposes two bounds for the standard clause encoding of random simple 4-regular 3-XOR systems with independent uniform right-hand sides. The paper claims that, with probability tending to one as the number of variables $n$ grows, the system is unsatisfiable and the following bounds apply.

| Proposed result | Conditions and conclusion |
|---|---|
| **Theorem 1 · Unrestricted PR⁻** | Every refutation requires at least $2^{\beta n}$ clause additions for a constant $\beta>0$. There is no limit on clause width, witness size or the number of wide additions. |
| **Theorem 2 · Growing exceptions** | For $w=o(n)$ and $\ln(K+2)=o(n)$, at most $K$ distinct non-RUP clauses wider than $w$ are allowed. The lower bound then has the stronger form $2^{cn-o(n)}$ with Podgorski's constant $c$, also used in Paper 13. |

Both results also cover proofs that delete derived clauses. All original clauses must stay active and all variables must come from the input. The results concern proof length and leave P versus NP unresolved.

**What changed since Paper 14?** Paper 14 counted each wide exception separately. Theorem 2 counts a clause only once if it is ever added above the width limit without a reverse unit propagation (RUP) justification. For example, $w=\lceil n^{0.9}\rceil$ and $K=\lfloor 2^{\sqrt n}\rfloor$ qualify. RUP additions are unrestricted. Repeated additions still count toward total proof length.

## Prior work

Podgorski's preprint ([Zenodo 10.5281/zenodo.24883939](https://doi.org/10.5281/zenodo.24883939), 8 December 2026) proves the first exponential lower bound for SPR⁻, on the same random family. It also covers PR steps whose witnesses set few variables outside the clause, and it lists PR refutations of large discrepancy as an open problem. Theorem 1 addresses that problem. The random family, the constants, the expansion and width lemmas and the flip-detection idea come from that preprint. Section 19 of the paper lists each use. A search of public sources on 30 December 2026 found no other lower bound for PR steps of large discrepancy.

## Reading guide

- [Manuscript source](LockLab-15.tex) · [Audit source](LockLab-15-Audit.tex) · [Verification runner](Verify.py) · [Checks and recorded outputs](checks/) · [SHA-256 manifest](SHA256SUMS)
- Sections 3–9 develop the lemmas shared by the two arguments. Sections 10–11 give the width argument. Sections 12–16 give the length argument and the growing-exception theorem.
- Section 17 compares proof systems using external results. Section 19 credits prior work and records the priority check. Neither main proof depends on those comparisons.
- The eight-page internal audit examines both arguments and documents the repaired assumption in Lemmas 16 and 22. Independent review remains outstanding, and the priority check covers public sources only.

## Try the four-equation example

[Section 18’s example](checks/xor_example.py) checks the selected equations against all 16 required input clauses. It then checks the contradiction and independently tries all 64 assignments. The example illustrates a short algebraic certificate. The asymptotic lower bound concerns a family of growing instances.

From this directory, run the following with Python 3.10 or newer.

    python3 checks/xor_example.py

## Replay

The scripts use only the Python standard library. From this directory or the extracted LockLab-15 folder, run one of the following commands. The repository manifest covers 25 files including the ZIP. The manifest inside the ZIP covers its 24 payload files.

    python3 Verify.py
    python3 Verify.py --jobs 3
    python3 Verify.py --manifest-only

Recorded outputs use CPython 3.12.16. The first two commands check the manifest and run all nine scripts in isolated subprocesses. The second permits three concurrent processes. The third checks only the manifest. Exact outputs are compared after line-ending normalization. The two older scripts allow a very small relative tolerance for platform math-library rounding. To review results without running the scripts, read each matching .txt file under checks.

## Test map

| Script under checks | Scope |
| --- | --- |
| [xor_example.py](checks/xor_example.py) · [Output](checks/xor_example.txt) | The row certificate from Section 18, changed or missing inputs, exhaustive truth table |
| [closing_check.py](checks/closing_check.py) · [Output](checks/closing_check.txt) | Witness-side and direct leaf closures, stronger stored subclauses, guard removal and replay of 59,221 resolution inferences |
| [fresh_core.py](checks/fresh_core.py) · [Output](checks/fresh_core.txt) | Three-variable exhaustive witness transformation test across 17,902 databases |
| [guard_checks.py](checks/guard_checks.py) · [Output](checks/guard_checks.txt) | Earlier two- and three-variable tests, counterexample to adding units in the PR database, exact adaptive sampling on four disjoint triples |
| [width_checks.py](checks/width_checks.py) · [Output](checks/width_checks.txt) | Exact rational inequalities, row toggles and lifted unit-resolution derivations |
| [rate_check.py](checks/rate_check.py) · [Output](checks/rate_check.txt) | Decimal interval bounds and exact fractions, including finite floors and exponent margins. Does not construct the large instances |
| [checks13.py](checks/checks13.py) · [Output](checks/checks13.txt) | Earlier witness completion, boundary, exceptional row pairs and rounding checks |
| [checks14.py](checks/checks14.py) · [Output](checks/checks14.txt) | Earlier forcing, width separation, boundary and resolution restriction checks |
| [finite.py](checks/finite.py) · [Output](checks/finite.txt) | Earlier ordered-generator calculations for the separate additive note. Retained as a nonessential control |

The two named growth examples are the polynomial budget with square-root width and the subexponential budget with width n to the power 0.9. For a direct check of the width proof, the arithmetic script uses h=11t. The B=20 length calculation is an additional comparison with the stronger local-forcing premise. The manuscript uses its original larger B for that length argument.

## Rebuild the documents

Verify the package before compiling. Use a separate directory for the rebuild because PDF metadata and fonts may differ. With TeX Live, Latin Modern, microtype, fancyhdr, xurl, hyperref and the standard AMS packages installed, copy the two .tex files to that directory and run the following there.

    pdflatex -halt-on-error LockLab-15.tex
    pdflatex -halt-on-error LockLab-15.tex
    pdflatex -halt-on-error LockLab-15-Audit.tex
    pdflatex -halt-on-error LockLab-15-Audit.tex

The documents require no external figures, bibliography database or shell escape. The scripts do not require TeX.

## Evidence and limits

The adversarial audit is an internal, AI-assisted mathematical review with finite stress checks. No external peer review, formal proof or priority certification is claimed. The proof system retains every original input and uses no fresh variables. A bound on proof length does not settle the complexity of deciding SAT. The comparisons with input deletion rely on Chi's December 2026 preprint. Its reference 9, Chi's own manuscript on XOR formulas, is unpublished and could not be checked. See the [earlier working papers at the revision used for the audit](https://github.com/helenristov/pnp-lab/tree/6d4c19e9cc6da298c3203a01183f0154e3cc744b/research-papers).
