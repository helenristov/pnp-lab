<a name="top"></a>

# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/title-dark.svg"><img alt="LockLab — Structural recognition in Boolean satisfiability" src="docs/title-light.svg" width="100%"></picture>

<img src="docs/section.svg" width="4" height="15" alt=""> **Explore LockLab**<br>
[Interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Research achievements](#research) · [Benchmarks](papers/LockLab-Note-36.pdf) · [Run the solvers](#run) · [All 40 studies](papers/README.md) · [Roadmap](ROADMAP.md)

<img src="docs/section.svg" width="4" height="15" alt=""> **Research and verification**<br>
[Originality shortlist](papers/LockLab-Originality-Shortlist.pdf) · [Proof and prior findings review](papers/LockLab-Notes-40-41-Review.pdf) · [Full research report · 324 pages](papers/LockLab-Full-Studies.pdf) · [Evidence and open claims](papers/REVIEW.md) · [Reproduce the results](papers/README.md#reproduction)

I started LockLab with a simple question. If checking a combination is easy, why can finding one be so hard? That lock analogy grew into a family of Boolean satisfiability (SAT) solvers and 40 research notes.

**LockLab studies how much search a solver can avoid by recognizing mathematical structure.** Our flagship solvers, [Native and Native+](solvers/), combine logical deductions, linear algebra and branching to find a satisfying assignment or establish that none exists.

<details>
<summary><strong>🔐 Before We Learned to Speak SAT — A Translation Guide</strong></summary>

<p>Forty research notes and a family of SAT solvers later, it seemed appropriate to learn the official vocabulary.</p>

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
<a name="3-breakthroughs-and-key-insights"></a>

## <img src="docs/section.svg" alt=""> Research achievements

### Potentially original contributions

The [originality shortlist](papers/LockLab-Originality-Shortlist.pdf) compares these ten claims with earlier work. Independent review is still needed to establish originality.

<table>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-42.pdf"><img src="docs/note-42.svg" width="56" height="54" alt="Note 42"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-42.pdf">Exact residual-rank thresholds</a></strong> · <em>Working draft</em><br>
The draft gives the exact minimum rank needed as follow-up questions fix more bits. With at most 1,024 affine pieces in the example, fixing 102 bits instead of 101 raises the optimum from <strong>500 to 501</strong>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-03.pdf#page=6"><img src="docs/note-03.svg" width="56" height="54" alt="Note 03"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-03.pdf#page=6">Projective 3-SAT</a></strong> · <em>Proposed reduction</em><br>
The construction would encode general 3-SAT by changing only literal signs on a fixed geometric pattern. Each solution on the variables used in the input would extend uniquely.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-17.pdf#page=9"><img src="docs/note-17.svg" width="56" height="54" alt="Note 17"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-17.pdf#page=9">Separation between discovery and proof complexity</a></strong> · <em>Preliminary proof</em><br>
Linear algebra recovers the unique solution in the proposed family. Certifying any permitted small first substitution would require an exponentially long resolution proof. See Notes <a href="papers/LockLab-Note-18.pdf">18</a>, <a href="papers/LockLab-Note-19.pdf">19</a> and the <a href="papers/LockLab-Note-26.pdf">audit in Note 26</a>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-20.pdf#page=3"><img src="docs/note-20.svg" width="56" height="54" alt="Note 20"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-20.pdf#page=3">Balanced sign transformations</a></strong> · <em>Constructed example</em><br>
Four formulas on 81 variables have <strong>4, 2, 2 or 0 solutions</strong> while preserving the variable triples, each variable’s sign counts and each clause’s sign parity.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-08.pdf"><img src="docs/notes-08-09.svg" width="56" height="54" alt="Notes 08–09"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-09.pdf">Exact repair complexity</a></strong><br>
For a family of conditional XOR repairs, the notes give the exact number of bits a repair must read in the worst case and on average.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-10.pdf"><img src="docs/note-10.svg" width="56" height="54" alt="Note 10"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-10.pdf">Universal repair hardness</a></strong> · <em>Proposed result</em><br>
The note claims that deciding whether one target literal is reachable from every solution is coNP-complete for any fixed positive limit on bit changes.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-19.pdf#page=6"><img src="docs/note-19.svg" width="56" height="54" alt="Note 19"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-19.pdf">Parity information loss</a></strong><br>
Exponentially many formulas share the same parity summary, yet each has a different unique solution.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Affine-Lower-Bounds.pdf#page=5"><img src="docs/affine-review.svg" width="56" height="54" alt="Affine review"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Affine-Lower-Bounds.pdf">An abrupt compression threshold</a></strong> · <em>Working draft</em><br>
In the one-piece example, letting a question fix three variables instead of two raises the minimum rank from <strong>zero to the full dimension <i>n</i></strong>.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-14.pdf"><img src="docs/notes-14-15.svg" width="56" height="54" alt="Notes 14–15"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-15.pdf">Separation between representation measures</a></strong><br>
On the same family of grids, the rank required by one method grows linearly with the number of variables. The other method’s largest required block stays at seven.</td>
</tr>
<tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-43.pdf"><img src="docs/note-43.svg" width="56" height="54" alt="Note 43"></a></td>
<td valign="middle"><strong><a href="papers/LockLab-Note-43.pdf">Exact information requirements</a></strong> · <em>Working draft</em><br>
For sufficiently large <i>n</i>, even a family of satisfiable formulas needs as much fixed-length storage as general 3-CNF when a shared reader must answer every question fixing up to three variables.</td>
</tr>
</table>

<details>
<summary><strong>Six more mathematical claims and two experiments</strong></summary>

<ul>
<li><strong>Exact repair costs.</strong> On a family with 5k + 1 variables, restricted XOR repairs need 2k reads in the worst case. For a fixed switch direction, the optimal adaptive mean is 1.5k on uniform source models that must change. Notes <a href="papers/LockLab-Note-08.pdf">08</a>–<a href="papers/LockLab-Note-09.pdf">09</a></li>
<li><strong>One target for every solution.</strong> Can we choose one variable and value that every solution can reach within a fixed number of bit changes while satisfying the formula? The note claims coNP-completeness for every fixed positive budget. Note <a href="papers/LockLab-Note-10.pdf">10</a></li>
<li><strong>What parity summaries lose.</strong> For n ≥ 4 with n not divisible by three, 2ⁿ formulas share one sorted parity summary. Each has a different unique solution. Note <a href="papers/LockLab-Note-19.pdf">19</a></li>
<li><strong>A jump from zero to full rank.</strong> With one affine piece, the example needs rank zero for questions fixing up to two bits and rank n when three bits may be fixed. <a href="papers/LockLab-Affine-Lower-Bounds.pdf">Affine review</a></li>
<li><strong>Two measures on the same grid.</strong> One method needs rank at least 4b² on a b × b grid. For the seven-variable example, the other method’s largest required block stays at seven. Notes <a href="papers/LockLab-Note-14.pdf">14</a>–<a href="papers/LockLab-Note-15.pdf">15</a></li>
<li><strong>Exact storage for reusable answers.</strong> For sufficiently large n, a family of satisfiable formulas needs as many bits as general 3-CNF to answer every question fixing up to three variables under the shared-reader model. Note <a href="papers/LockLab-Note-43.pdf">43</a></li>
</ul>

<p><strong>Controlled experiments</strong></p>

<ul>
<li><strong>Repair order.</strong> Changing the order of repair checks reproduced three search costs on one formula. Native’s first repair and remaining budget predicted the exact split count on 128 further shuffles of that input. Notes <a href="papers/LockLab-Note-33.pdf">33</a>, <a href="papers/LockLab-Note-39.pdf">39</a></li>
<li><strong>Hidden parity.</strong> Changing four literal occurrences hid two equations and cut immediate decisions from 160 to 46. Rewriting increased completions from 1,054 to 1,120 on the controlled panel and added none on a separate 1,776-case panel. Notes <a href="papers/LockLab-Note-29.pdf">29</a>–<a href="papers/LockLab-Note-30.pdf">30</a></li>
</ul>

</details>

---

### Other accomplishments

<a name="benchmark-results"></a>
<a name="2-solver-benchmark-results"></a>

#### 1. Weighted variable selection helped Native solve 15 more formulas

<table><tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-36.pdf"><img src="docs/note-36.svg" width="56" height="54" alt="Note 36"></a></td>
<td valign="middle"><strong>Native solved 41 of 48 dense random 3-SAT formulas.</strong> On this benchmark, that was more than twice MiniSat’s total and more than three times Glucose’s.</td>
</tr></table>

| Solver | Solved | Completion rate |
|---|---:|---:|
| **LockLab Native** | **41/48** | **85.4%** |
| Native with simpler variable ranking | 26/48 | 54.2% |
| MiniSat 2.2 | 19/48 | 39.6% |
| Glucose 4.2 | 13/48 | 27.1% |

When we simplified only the rule for choosing the next variable, Native lost 15 completions. **Thirteen of those formulas were unsatisfiable.** Weighted ranking helped Native prove that no solution existed.

Each formula had 250 variables and 1,065 clauses. Each completion required three correct runs within one CPU second apiece. The first 24 cases guided the study. The next 24 used fresh seeds from the same generator. On [80 separate SATLIB cases](papers/LockLab-Note-35.pdf), Native, Native+, MiniSat and Glucose all finished and MiniSat had the lowest mean time. [Trial logs](papers/LockLab-Note-36.zip)

#### 2. The same formula took zero or 65,535 search splits

<table><tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-39.pdf#page=8"><img src="docs/note-39.svg" width="56" height="54" alt="Note 39"></a></td>
<td valign="middle"><strong>Only the clause order changed.</strong> Native’s first repair attempt and its remaining budget predicted the exact split count on <strong>128 of 128</strong> additional shuffles of this one formula.</td>
</tr></table>

The 64 variables, 160 clauses and logical answer stayed fixed. The order changed how Native spent its limited repair budget before branching. Zero splits still involved computation.

In a [separate experiment](papers/LockLab-Note-36.pdf), changing the first two values Native tried cut median CPU time from **1,093 ms to 84 ms** on one instance, about a 13-fold speedup. MiniSat took 76 ms.

#### 3. Linear algebra reduced 262,144 candidates to 16 patterns

<table><tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-39.pdf#page=9"><img src="docs/note-39.svg" width="56" height="54" alt="Note 39"></a></td>
<td valign="middle"><strong>A 16,384-fold reduction in candidates.</strong> On the formula above, the linear equations left 18 independent choices. The remaining clauses could distinguish only four independent bits.</td>
</tr></table>

Checking 16 patterns per formula recovered **all 80 SAT and 80 UNSAT verdicts** in the OnePair family. Preprocessing and structural analysis also eliminated residual enumeration on 480 concealed encodings drawn from 160 source formulas.

Candidate reduction and speed can diverge. On 240 random formulas, five preprocessing rounds reduced the median residual dimension from 150 to 133 while mean CPU time **rose 20.6%**.

<details>
<summary><strong>How the residual projection bound works</strong></summary>

For a consistent system <i>Ax</i> = <i>b</i> over the binary field, let the columns of <i>K</i> form a basis of the kernel of <i>A</i>. Let <i>P</i> select the variables appearing in the remaining clauses. The residual dimension <i>q</i> counts the independent bits visible to those clauses.

<!-- TeX: q=\operatorname{rank}(PK)=\operatorname{rank}\begin{pmatrix}A\\P\end{pmatrix}-\operatorname{rank}(A). -->
<p align="center"><img alt="q = rank(PK) = rank of the matrix formed by stacking A above P, minus rank(A)." src="docs/residual-projection.svg" width="378"></p>

For input length <i>N</i>, explicit enumeration takes at most

<!-- TeX: T(N)\leq\operatorname{poly}(N)\,2^q. -->
<p align="center"><img alt="T(N) ≤ poly(N) × 2 to the power q." src="docs/residual-runtime.svg" width="210"></p>

In this example 2<sup>18</sup> / 2<sup>4</sup> = 16,384 linear candidates share each pattern. In another [constructed example](papers/LockLab-Note-20.pdf), six independent choices described all 64 models of a 209,952-variable formula.

</details>

#### 4. Established mathematical limits on compression

<table><tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-40.pdf#page=2"><img src="docs/note-40.svg" width="56" height="54" alt="Note 40"></a></td>
<td valign="middle"><strong>LockLab derived an exact arithmetic characterization of the minimum residual dimension</strong> of a single affine representation that preserves the number of satisfying assignments.</td>
</tr></table>

For a formula with $M>0$ satisfying assignments, the minimum depends only on $M$.

$$
\boxed{q_{\min}=\lceil\log_2 M\rceil-\nu_2(M)}
$$

Here $\nu_2(M)$ counts how many times $M$ can be divided evenly by two.

**Some formulas are easy to satisfy yet resist logarithmic compression.** In one [17-variable example](papers/LockLab-Note-40.pdf#page=3), setting a single variable to true satisfies every clause. Preserving the exact count of **72,097 solutions** requires all 17 dimensions.

This example belongs to an infinite family that rules out one proposed route to a universal polynomial-time SAT solver. In this framework, no rewrite can preserve the exact solution count for every formula and guarantee $q=O(\log N)$, where $N$ is the input length.

<details>
<summary><strong>Why all 17 dimensions are necessary</strong></summary>

Each accepted pattern represents the same number of solutions, and that number is a power of two. An odd total forces each pattern to represent exactly one solution. Sixteen bits distinguish only 65,536 patterns, too few for 72,097 solutions.

The example is the $k=8$ member of the family $F_k=\bigwedge_{i=1}^k(x\lor y_i\lor z_i)$ with distinct pairs. Setting $x$ to true gives $4^k$ solutions. Setting it to false gives $3^k$ more. For every $k\geq 1$, the sum $M=4^k+3^k$ is odd and exceeds half of all possible assignments. The minimum is therefore $q_{\min}=2k+1=n$, the full number of variables.

This bound applies to the representation. It gives no lower bound on the time required to decide SAT in general.

</details>

#### 5. Connected representation complexity to P versus NP

<table><tr>
<td width="68" align="center" valign="middle"><a href="papers/LockLab-Note-40.pdf#page=5"><img src="docs/note-40.svg" width="56" height="54" alt="Note 40"></a></td>
<td valign="middle"><strong>What a rewrite must preserve determines how far it can compress a formula.</strong> LockLab distinguished three requirements in its representation framework.</td>
</tr></table>

| Requirement | Governing mathematical property |
|---|---|
| Preserving the number of solutions | Arithmetic divisibility |
| Preserving the complete solution set | Affine geometry and Fourier dimension |
| Preserving satisfiability | Decision complexity |

For satisfiability alone, LockLab established a **conditional equivalence** in [Note 41](papers/LockLab-Note-41.pdf#page=3). A single deterministic polynomial-time rewrite can achieve logarithmic residual dimension $q=O(\log N)$ for every 3-CNF formula **if and only if P = NP**. The rewrite must preserve satisfiability and produce an explicit residual test that runs in polynomial time.

**P versus NP remains open.** Once the verdict is known, a constant can encode it. The challenge is to construct the representation efficiently for every input.

<details>
<summary><strong>How the three requirements change the minimum dimension</strong></summary>

In the 17-variable example, keeping the 65,536 solutions with $x$ true and discarding the other 6,561 preserves the SAT verdict. If we later fix $x$ to false, those 6,561 are the only solutions left. [Note 41](papers/LockLab-Note-41.pdf#page=4)

In $F_k$, one variable can satisfy every clause. In $G_k$, one variable selects which of two blocks must be all ones. The table gives the minimum residual dimension for each family, with $n$ denoting the number of variables. [Note 40](papers/LockLab-Note-40.pdf#page=5)

| What must be preserved | $F_k$ | $G_k$ |
|---|---:|---:|
| Exact solution count | $n$ | $0$ |
| Complete solution set | $n$ | $n$ |
| SAT or UNSAT alone | $0$ | $0$ |

</details>

**[Proof and prior findings review](papers/LockLab-Notes-40-41-Review.pdf)** · [Proof verification package](papers/LockLab-Notes-40-41-Review.zip) · AI-assisted review, pending external peer review.

<a name="how-unified-works"></a>
<a name="5-how-the-unified-solver-works"></a>
<a name="reproduce-the-work"></a>
<a name="run"></a>
<a name="6-code-to-reproduce-the-work"></a>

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

[Solver source code](solvers/) · [Reproduce the results](papers/README.md#reproduction)

<a name="research-references"></a>
<a name="7-research-references"></a>
<a name="research-references-and-historical-letters"></a>
<a name="-research-references-and-historical-letters"></a>
<a name="research-papers"></a>
<a name="4-research-papers-by-focus-area"></a>
<a name="roadmap"></a>

## <img src="docs/section.svg" alt=""> Research references

[Research library](papers/README.md) · [Papers by focus area](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-papers) · [Research roadmap](ROADMAP.md) · [Full bibliography](https://github.com/helenristov/pnp-lab/blob/4f35ef782df2b398b6a34885254692a3058c6615/README.md#research-references) · [Cook’s statement of P versus NP](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf)

<a name="historical-letters"></a>
<a name="8-historical-letters-of-interest"></a>

**Historical letters**

- [Alan Turing to Max Newman, circa 1940](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) · Finding and checking proofs.
- [John Nash to the NSA, 1955](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) · How computational effort can grow with key length.
- [Kurt Gödel to John von Neumann, 1956](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) · How quickly a machine might decide whether a proof of a given length exists.

---

[Web Edition](docs/LockLab-README.html) (download and open in a browser) · [Previous README](https://github.com/helenristov/pnp-lab/blob/a37eeec9865700cfa476b40f33752831dfda9e45/README.md) · [Research archive](archive/) · [Back to top](#top)
