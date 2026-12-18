# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

[Interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Five research findings](#research) · [Run the solvers](#run) · [All 38 studies](papers/) · [Roadmap](ROADMAP.md) · [Styled HTML](docs/LockLab-README.html)

I started LockLab with a simple question. If checking a combination is easy, why can finding one be so hard? That lock analogy grew into a family of Boolean satisfiability (SAT) solvers and 38 research notes.

**LockLab studies how much search a solver can avoid by recognizing mathematical structure.** Our flagship solvers, [Native and Native+](solvers/), combine logical deductions, linear algebra and branching to find a satisfying assignment or establish that none exists.

**[Read the proof and prior-art review](papers/LockLab-Notes-40-41-Review.pdf)** · [Full research report · 307 pages](papers/LockLab-Full-Studies.pdf)

<details>
<summary><strong>🔐 Before We Learned to Speak SAT — A Translation Guide</strong></summary>

<p>Thirty-eight research notes and a family of SAT solvers later, it seemed appropriate to learn the official vocabulary.</p>

<table><thead><tr><th>Original LockLab</th><th>Conventional SAT</th><th>What we actually meant</th></tr></thead><tbody><tr><td>Lock</td><td>Boolean formula</td><td>The problem.</td></tr>
<tr><td>Dial</td><td>Boolean variable</td><td>Something we can change.</td></tr>
<tr><td>Dial position</td><td>Truth value</td><td>Zero or one.</td></tr>
<tr><td>Combination</td><td>Truth assignment</td><td>A candidate solution.</td></tr>
<tr><td>Working key</td><td>Satisfying assignment</td><td>We’re in.</td></tr>
<tr><td>Impossible lock</td><td>Unsatisfiable formula</td><td>No amount of fiddling will help.</td></tr>
<tr><td>Safe turn</td><td>Satisfiability-preserving assignment</td><td>A decision we can justify.</td></tr>
<tr><td>Hidden gears</td><td>Logical dependencies</td><td>Things were connected all along.</td></tr>
<tr><td>Trying every combination</td><td>Exhaustive search</td><td>There goes the weekend.</td></tr>
<tr><td>Locksmith</td><td>SAT solver</td><td>Someone had to do it.</td></tr>
<tr><td>Universal master key</td><td>Polynomial-time algorithm for SAT</td><td>Still accepting applications.</td></tr>
</tbody></table>

<p><em>No physical locks were picked during this research. Several mathematical assumptions, however, did not survive testing.</em></p>
</details>

<a name="research"></a>
<a name="key-findings"></a>

## <img src="docs/section.svg" alt=""> Research achievements

<a name="benchmark-results"></a>

### 1. Weighted variable selection helped Native solve 15 more formulas

> **Native solved 41 of 48 dense random 3-SAT formulas.** On this benchmark, that was more than twice MiniSat’s total and more than three times Glucose’s. [Note 36](papers/LockLab-Note-36.pdf)

| Solver | Solved | Completion rate |
|---|---:|---:|
| **LockLab Native** | **41/48** | **85.4%** |
| Native with simpler variable ranking | 26/48 | 54.2% |
| MiniSat 2.2 | 19/48 | 39.6% |
| Glucose 4.2 | 13/48 | 27.1% |

When we simplified only the rule for choosing the next variable, Native lost 15 completions. **Thirteen of those formulas were unsatisfiable.** Weighted ranking helped Native prove that no solution existed.

Each formula had 250 variables and 1,065 clauses. Each completion required three correct runs within one CPU second apiece. The first 24 cases guided the study. The next 24 used fresh seeds from the same generator. On [80 separate SATLIB cases](papers/LockLab-Note-35.pdf), Native, Native+, MiniSat and Glucose all finished and MiniSat had the lowest mean time. [Trial logs](papers/LockLab-Note-36.zip)

### 2. The same formula took zero or 65,535 search splits

> **Only the clause order changed.** Native’s first repair attempt and its remaining budget predicted the exact split count on **128 of 128** additional shuffles of this one formula. [Note 39](papers/LockLab-Note-39.pdf#page=8)

The 64 variables, 160 clauses and logical answer stayed fixed. The order changed how Native spent its limited repair budget before branching. Zero splits still involved computation.

In a [separate experiment](papers/LockLab-Note-36.pdf), changing the first two values Native tried cut median CPU time from **1,093 ms to 84 ms** on one instance, about a 13-fold speedup. MiniSat took 76 ms.

### 3. Linear algebra reduced 262,144 candidates to 16 patterns

> **A 16,384-fold reduction in candidates.** On the formula above, the linear equations left 18 independent choices. The remaining clauses could distinguish only four independent bits. [Note 39](papers/LockLab-Note-39.pdf#page=9)

Checking 16 patterns per formula recovered **all 80 SAT and 80 UNSAT verdicts** in the OnePair family. Preprocessing and structural analysis also eliminated residual enumeration on 480 concealed encodings drawn from 160 source formulas.

Candidate reduction and speed can diverge. On 240 random formulas, five preprocessing rounds reduced the median residual dimension from 150 to 133 while mean CPU time **rose 20.6%**.

<details>
<summary><strong>How the residual projection bound works</strong></summary>

For a consistent system $Ax=b$ over the binary field, let the columns of $K$ form a basis of the kernel of $A$. Let $P$ select the variables appearing in the remaining clauses. The residual dimension $q$ counts the independent bits visible to those clauses.

$$
q=\operatorname{rank}(PK)=\operatorname{rank}\begin{pmatrix}A\\P\end{pmatrix}-\operatorname{rank}(A).
$$

For input length $N$, explicit enumeration takes at most

$$
T(N)\leq\operatorname{poly}(N)\,2^q.
$$

In this example $2^{18}/2^4=16{,}384$ linear candidates share each pattern. In another [constructed example](papers/LockLab-Note-20.pdf), six independent choices described all 64 models of a 209,952-variable formula.

</details>

### 4. An easy formula can resist compression

> **A single choice opens this 17-variable lock. Preserving its exact solution count takes all 17 dimensions.** [Note 40](papers/LockLab-Note-40.pdf#page=3)

Every clause shares the same positive variable. Setting it to true satisfies every clause. Yet the 17-variable example has **72,097 solutions**, an odd number larger than half the possible assignments. This example belongs to an infinite family. It rules out a universal logarithmic bound for a single affine representation that preserves the exact count.

<details>
<summary><strong>Why the exact count forces a lower bound</strong></summary>

For a positive model count $M$, the minimum residual dimension in this framework is

$$
q_{\min}=\left\lceil\log_2 M\right\rceil-\nu_2(M),
$$

where $\nu_2(M)$ counts the factors of two in $M$. Each accepted pattern contributes the same power of two in models. An odd count forces that power to equal one.

For $F_k=\bigwedge_{i=1}^k(x\lor y_i\lor z_i)$ with distinct pairs, $M=4^k+3^k$ and $n=2k+1$. Thus $q\geq n$, which eventually exceeds $c\log_2 N$ for any fixed $c$. This limits the representation. It gives no lower bound on general SAT decision time.

</details>

### 5. Preserving one answer can cost less than preserving every solution

> **Keeping 65,536 solutions and discarding 6,561 left the SAT answer unchanged.** Fix the shared variable to false, though, and the discarded solutions are the only ones left. [Note 41](papers/LockLab-Note-41.pdf#page=4)

The two families in [Note 40](papers/LockLab-Note-40.pdf#page=5) show how the minimum residual dimension changes with the information we keep. In $F_k$ one variable can satisfy every clause. In $G_k$ one variable selects which of two blocks must be all ones.

| What must survive? | Governing property | $F_k$ | $G_k$ |
|---|---|---:|---:|
| Exact solution count | Arithmetic divisibility | $n$ | $0$ |
| Complete solution set | Affine geometry and Fourier dimension | $n$ | $n$ |
| SAT or UNSAT alone | Decision complexity | $0$ | $0$ |

**P versus NP remains open.** Once the verdict is known, a constant can represent it. The challenge is finding the right representation efficiently. Under [Note 41’s assumptions](papers/LockLab-Note-41.pdf#page=3), a universal rewrite must preserve satisfiability on every 3-CNF and leave an explicit, efficiently evaluable residual test.

$$
\mathrm{P}=\mathrm{NP}\iff\text{a polynomial-time universal rewrite achieves }q=O(\log N).
$$

The proof establishes this equivalence. Whether such a deterministic polynomial-time rewrite exists remains unresolved.

**[Proofs and prior art](papers/LockLab-Notes-40-41-Review.pdf)** · [Verification code](papers/LockLab-Notes-40-41-Review.zip) · AI-assisted review, pending external peer review.

<a name="how-unified-works"></a>
<a name="reproduce-the-work"></a>
<a name="run"></a>

## <img src="docs/section.svg" alt=""> Run the solvers

Start with **Native**. Try **Native+** to test additional variables before branching on selected sparse formulas. Both support up to 256 variables.

Use Linux or WSL with Python 3.12, matching development headers and a C++17 compiler. The first two solver commands compile their builds in temporary directories. The last command checks archived files and selected benchmark results.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python -B solvers/solve.py --solver native solvers/examples/sat.cnf
python -B solvers/solve.py --solver native-plus solvers/examples/unsat.cnf
python -B papers/check.py
```

[Solver guide](solvers/) · [Reproduce the studies](papers/README.md#reproduction) · [Research archive](archive/)

<a name="research-references"></a>
<a name="historical-letters"></a>
<a name="research-papers"></a>
<a name="roadmap"></a>

## <img src="docs/section.svg" alt=""> Research references and historical letters

[Research library](papers/) · [Papers by focus area](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-papers) · [Research roadmap](ROADMAP.md) · [Claim review](papers/REVIEW.md) · [Full bibliography](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-references) · [Cook’s statement of P versus NP](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf)

- [Alan Turing to Max Newman, circa 1940](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) · Finding and checking proofs.
- [John Nash to the NSA, 1955](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) · How computational effort can grow with key length.
- [Kurt Gödel to John von Neumann, 1956](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) · How quickly a machine might decide whether a proof of a given length exists.
