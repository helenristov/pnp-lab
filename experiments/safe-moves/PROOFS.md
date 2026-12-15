# When the full key is easier to exhibit than a safe first move

Boolean Lock Lab · Note 17 · 15 December 2026 · Exploratory mathematical appendix

This is a proposed argument for a restricted proof model. It has not been peer reviewed. No priority claim is made. The experiment and the asymptotic argument are separate. Finite tests do not prove the theorem. The existence construction below is probabilistic and does not require generating the asymptotic examples in the benchmark.

## 1. What would suffice

Take a normalized CNF $F$ with at most three distinct variables per clause and input length $N$ bits. Use dense names for the live variables. If a uniform polynomial algorithm on **every** input either decides the instance or removes at least one live variable while preserving satisfiability, stays in the same domain, keeps every intermediate encoding polynomial in the original size, and records a polynomial-time lift, iteration takes at most $n$ successful reductions. Recover a key by reversing the lifts. The polynomial bounds must be uniform, including on impossible inputs. A fixed fractional decrease is unnecessary. A terminal algorithm costing $\mathrm{poly}(N)2^r$ with $r\le c\log_2 N$ would also suffice. An OPEN outcome fails this requirement.

There is always a simple conditional rule for one dial. Write

$$
F=H \wedge \bigwedge_i (x\vee A_i)\wedge \bigwedge_j(\neg x\vee B_j),
$$

with $H,A_i,B_j$ free of $x$. Set $x=\bigvee_i\neg A_i$, taking the empty OR as false. The exact residual is

$$
\exists x\,F \equiv H\wedge\bigwedge_{i,j}(A_i\vee B_j).
$$

If every $A_i$ holds, take $x=0$. Otherwise a false $A_i$ requires $x=1$ and the pairs force every $B_j$. Necessity follows by resolution. One step may create a quadratic number of pairs and clauses of width four from triples. Iteration has no size guarantee from this identity alone. This is the familiar Davis–Putnam elimination principle [2].

## 2. The rule being tested

Replace each live dial in a nonempty set $U$ by 0, 1, or a possibly negated **surviving** variable. Fix all other variables. Denote this map by $\sigma$. Apply it simultaneously. Delete true clauses and tautologies, erase false literals and merge duplicates. Write $G=F[\sigma]$. An image always has width at most three. Require an ordinary resolution derivation from $F$ of each surviving image clause that is not already an input clause. Weakening (adding literals) is allowed. No fresh variables, extension axioms, global semantic oracles or other proof rules are included.

On any assignment $a$ of the survivors, $G(a)$ is exactly the value of $F$ on the assignment obtained by evaluating the replacement expressions in $a$. Consequently $G\Rightarrow\exists U\, F$. The derivations certify $F\Rightarrow G$, so

$$
G\equiv \exists U\,F.
$$

This preserves all extendible settings of surviving variables. Some original keys may share the same lift. For instance $x\vee y$ permits setting $x=1$ without forcing $x=1$ in every key. The rule strictly separates **safety** from **necessity**. A key obtained by replacing every variable with its value in that key makes all images true, with no inference required. The computational task then lies in discovering the key.

**Exact retrospective test.** Given the entire key set $K$, a one-dial replacement is safe in the above semantic sense exactly when $\sigma(K)\subseteq K$. When $B$ dials are fixed, $B+B(B-1)=B^2$ replacements leave every key unchanged. Each fixed target can take the matching constant or copy any other fixed dial with the matching sign. These rules can remove variables even though they change no key.

In example 17012809, $B=121$ and all 50 keys have been certified. Testing every signed replacement and constant gives 14,641 rules already obeyed and another 996 rules that change at least one key while staying within $K$. The latter comprise 8 constants and 988 signed copies. The other 17,131 rules break some key. Since $x_{31}=1$ requires $x_{76}=x_{98}=1$, requiring $x_{31}=0$ changes 10 keys safely. Requiring $x_{31}=1$ breaks 30. This is a post hoc count using the entire key set. In contrast, the first-move audit uses just the original clauses. Its zero means all the allowed bounded tests failed.

The implementation tries $|U|=1$. To derive an image $D$, falsify its literals and propagate units. If needed, try every still-free pivot until both settings lead to refutations at the next depth. Pivots can differ between branches and image clauses. A tree of depth at most $d$ certifies the clause. With fixed $d$ the search costs at most $\mathrm{poly}(N)(2n)^d$ per image, up to a constant for summing levels. There are at most $2n^2$ candidates per iteration and at most $n$ substitutions. Clause counts never increase.

**Connection to resolution.** At a failed leaf the restricted formula admits a unit-resolution refutation of width at most three. Append the negations of the assumptions to each line. Every needed starting line is then a weakening of an original clause. Resolve away the two child pivots as the proof returns to the root. Width is at most $3+|D|+d$. The implemented constants have $|D|\le 2,d\le2$ and signed copies have $|D|\le3,d\le1$. Thus width seven suffices. The proofs have polynomial length. Concatenate them as the formula shrinks. Unit-propagation contradictions at the root are covered by the same simulation.

**Finishing by tables.** The outgoing truth table over the remaining neighbors of an eliminated variable $x$ has at most $2^k\le N$ rows for $k=\lfloor\log_2 N\rfloor$. Record each forbidden row as the clause false precisely on that row. For a forbidden outgoing row, each value of $x$ must violate some original local constraint or earlier table. Weaken its offending clause to forbid that whole row with that value of $x$, then resolve on $x$. If the table produces a contradiction, this yields a polynomial-size resolution refutation. The same argument works for any fixed $k=O(\log N)$. Cost depends on the interface width even if there are many variables. Trying just one minimum-degree order is incomplete.

## 3. Restricted separation

For arbitrarily large $n$ there exist strict 3-CNFs with $\Theta(n)$ clauses and these properties.

* **Solvable family.** There is a unique key. It can be found from the clauses alone by Gaussian elimination over $\mathbb F_2$. Nevertheless, every certified substitution of between 1 and $\lfloor n/8\rfloor$ variables as defined above needs $2^{\Omega(n)}$ resolution lines. Deriving even one forced unit also needs exponential length.
* **Impossible family.** There are minimally unsatisfiable strict 3-CNFs on a linear number of live variables for which a resolution contradiction or the first certified substitution of **any** positive size needs $2^{\Omega(n)}$ lines. No nonempty autarky on live variables exists.

These two families need not have the same signs or clause sets. The lower bound concerns the certificates. It does not constrain SAT algorithms that can decide by a different argument, including algorithms that propose an entire key. The result on the solvable family explicitly demonstrates this distinction.

### 3.1. Small sets of clauses

Consider the bipartite graph of clauses and variables, ignoring signs. For a set $S$ of $t$ clauses let $v(S)$ count distinct variables and let $b(S)$ count those occurring exactly once in $S$. Suppose this graph has no cycle of length at most ten and for a constant $\delta>0$

$$
v(S)>7t/4\qquad (1\le t\le \delta n).
$$

Then $3t\ge 2v(S)-b(S)$, giving $b(S)>t/2$. For $2\le t\le5$ the induced incidence graph on those clauses and their variables is a forest, since a cycle there would have length at most $2t$. Its $3t$ edges give $v(S)\ge2t+1$, hence $b(S)\ge t+2$. Thus $b(S)>3$ throughout $2\le t\le\delta n$, including $t=6$ by strict inequality.

### 3.2. Why every new short clause is expensive

For any derived clause $C$, let $\mu(C)$ be the smallest number of input clauses that together imply $C$. Axioms cost at most one, weakening cannot increase cost, and resolution gives a cost at most the sum for the parents. For a smallest support $S$ of $C$, each variable occurring only once in $S$ occurs in $C$. Otherwise, remove its sole clause. Minimality gives an assignment satisfying the rest and falsifying $C$. Set that variable to satisfy the removed clause without changing the others or $C$, a contradiction. Hence $|C|\ge b(S)$.

A new non-tautological clause $D$ of width at most three, including the empty clause when implied, cannot have $\mu(D)=0$. It cannot have cost one since a non-tautological consequence of one strict triple must contain that triple. The boundary bound rules out every cost from two through $\delta n$. In a derivation of $D$ the first line with cost above $\delta n/2$ therefore has cost at most $\delta n$ and width above $\delta n/4$.

For clarity, the length bound for a **consequence** needs a transfer to a refutation. Restrict the formula by the partial assignment falsifying $D$. Restricting a derivation of $D$ gives a refutation of this restricted formula no longer than the original, by retaining subclauses when a pivot disappears. Conversely, any width-$w$ refutation of the restriction yields a derivation of $D$ of width at most $\max(3,w+|D|)$ by appending $D$ to each line and weakening the needed inputs. Thus refutation width on the restriction is $\Omega(n)$. Its input width is at most three and it has at most $n$ variables. Ben-Sasson and Wigderson [1, Corollary 3.6] give

$$
L\ge \exp\!\left(\Omega\!\left((W-w_0)^2/n\right)\right)=2^{\Omega(n)}.
$$

Here $W$ is minimum refutation width and $w_0$ initial width. Weakening can be removed from a refutation by retaining stronger subclauses. This use of [1] is standard proof complexity. The specific application below is the proposed Lock Lab argument.

### 3.3. Existence of suitable supports and a solvable signing

All probabilities refer to $n\to\infty$. Index the variables by $1,\ldots,n$. For each owner $i$, independently sample eight clauses of the first type and eight of the second. For each row take an independent ordered pair of distinct uniform partners $j,k$ different from $i$.

$$
(x_i\vee\neg x_j\vee\neg x_k),\qquad (\neg x_i\vee x_j\vee\neg x_k).
$$

Independently add $20n$ uniform distinct-variable triples with independent uniform signs among the four patterns with an odd number of positive literals. This gives $36n$ rows before trimming. The all-ones assignment has odd truth count on every row.

**Expansion.** Put $r=\lfloor7t/4\rfloor$. For a fixed $r$-set of variables, the mean number of rows entirely contained in it is at most

$$
16r(r/n)^2+20n(r/n)^3=36r^3/n^2.
$$

Only owners in the set can contribute owned rows. Sampling their partners without replacement within each row gives the stated upper bound. Independence across rows and the factorial moment bound give probability at most $(36er^3/(tn^2))^t$ for at least $t$ contained rows. Sum over the at most $(en/r)^r$ sets. Using $t\le r\le 7t/4$ gives a bound $[C(t/n)^{1/4}]^t$ for a constant $C$. Choose a sufficiently small fixed $\delta$ with $C\delta^{1/4}<1/2$. Summing up to $\sqrt n$ and then from $\sqrt n$ to $\delta n$ gives $o(1)$.

**Removing short cycles.** For any fixed incidence pattern on $v$ variable nodes and $h$ row nodes with $e$ specified edges the expected count of injective copies is $O(n^{v+h-e})$. Indeed choose the variable images in at most $n^v$ ways. For each row node with $l\in\{1,2,3\}$ specified neighbors, the sum over row labels of the probabilities of those incidences is $O(n^{1-l})$. There are $O(1)$ owned labels whose owner is among the prescribed neighbors, requiring $l-1$ additional hits. The other $O(n)$ labels require $l$ hits or are impossible. For distinct labels the choices are independent. Dropping the distinctness restriction in the sum of products only increases the bound.

Thus each simple cycle length from four through ten has bounded expected count. With high probability there are at most $\sqrt n$ such cycles. Two distinct such cycles at graph distance at most two would give a bounded connected pattern with at least two independent cycles, hence $e\ge v+h+1$. There are finitely many shapes and their total expected count is $O(1/n)$. With high probability no such pair occurs. Delete one clause on each short cycle. No variable belongs to two deleted clauses, since their cycle distance would be at most two. The remaining graph inherits expansion and has girth greater than ten. In particular two surviving triples share at most one variable. A particular owner loses at most one of its sixteen owned rows.

**Private partner pairs.** With high probability, for every nonempty $U$ of size $s\le n/8$ there is an $i\in U$ with at least three owned rows of **each** type whose two partners lie outside $U$, before trimming. For a fixed $i\in U$ each pair meets $U$ with probability at most $2(s-1)/(n-1)\le 2s/n$. Failure for that owner requires at least six of its eight pairs to meet $U$ in one of its two groups. By a union bound the probability is at most $2\binom86(2s/n)^6$. These events for a fixed $U$ use independent draws at different owners. The probability some $U$ has no suitable owner is at most

$$
\sum_{s=1}^{\lfloor n/8\rfloor}
 \left[3584e(s/n)^5\right]^s=o(1).
$$

At $s/n=1/8$ the bracket is below $0.30$, and up to $\sqrt n$ it tends uniformly to zero. After trimming there are still at least two such rows of each sign for a suitable owner.

**Unique key.** Suppose an assignment differs from all ones on the nonempty set $U$. If $|U|\le n/8$, a surviving positive-owner row with both partners outside $U$ is false. For larger distances let $p=|U|/n$. A random triple meets $U$ an odd number of times with probability $(1-(1-2p)^3)/2+O(1/n)$ by comparison with sampling with replacement. This is uniformly at least $1/4$ for all sufficiently large $n$ and $p>1/8$. Given an odd intersection, exactly one of the four sign patterns falsifies that assignment. Thus each extra row fails with probability at least $1/16$. Independently over $20n$ extra rows, the probability at most $\sqrt n$ fail is at most

$$
\sum_{j\le\sqrt n}\binom{20n}{j}(15/16)^{20n-j}
 \le\exp(-20n/16+o(n)).
$$

This beats the factor $2^n$ for all assignments. Removing the short cycles cannot restore any such key. All high-probability conditions therefore hold together. Complementing variables and permuting labels can hide the all-ones setting without changing any proof bounds.

**Small simultaneous substitutions.** For the suitable $i$ of an eliminated set $U$, a constant kills the owner literal of one type, yielding a new binary clause. For $x_i\gets\pm x_y$ choose an owned row with both partners outside $U$ and neither equal to $y$. Such a row exists because the surviving partner pairs for that owner are disjoint. Its new triple shares the partner pair with the old triple and differs at $i$. No input triple can equal it by the absence of four-cycles. Each case needs a new short consequence. Section 3.2 gives the length lower bound. It also applies to each forced unit.

**Global solution.** For every clause require the XOR of its literal truth values to equal one. The planted key satisfies that linear system and every solution of it satisfies the CNF. Since the key is unique, the system has full column rank. Gaussian elimination finds the key even under arbitrary signed permutations. This certifies a solution directly without a resolution proof of any unit or a sequence of partial substitutions. Section 3 proves a separation of two *tasks*. It says nothing about the cost of finding a SAT key by unrestricted means on general inputs.

### 3.4. Impossible inputs, even for a single large move

Use the same cleaned supports, now with independent uniform signs from all eight patterns. At least $6n$ clauses remain. The probability that any key works is at most $2^n(7/8)^{6n}=o(1)$. Fix an unsatisfiable signing. Choose an inclusion-minimal unsatisfiable subformula $M$. This is an existence step. The expansion and girth conditions persist. By Section 3.2 the empty clause has minimum support greater than $\delta n$. Consequently $M$ contains more than $\delta n$ rows and still uses $\Omega(n)$ variables by expansion applied to $\lfloor\delta n\rfloor$ of them.

Any simultaneous substitution eliminating a live variable must either introduce a new short image or produce a proper subset of $M$, since no remaining clause can mention the removed variable. That proper subset would be satisfiable by minimality. Lifting any such solution by the substitution would satisfy $M$, impossible. Thus every such substitution needs a new short clause. Section 3.2 applies regardless of the number removed. A resolution decision of UNSAT itself has the same length lower bound, as does any capped-table refutation via Section 2. A nonempty autarky on live variables would leave a satisfiable proper subset whose key could be extended using that autarky, also impossible.

The argument excludes a universal progress theorem **inside this certificate model**. Stronger satisfiability-preserving proof systems can introduce steps outside the model [3]. These lower bounds do not imply a lower bound against all SAT algorithms.

## 4. What breaks in the algebraic shortcut

Write $A_{ji}=1$ when dial $i$ occurs in clause $j$, and $b_j=1\oplus(\#\text{ negative literals in }j\bmod 2)$. Work over $\mathbb F_2$. Let $e=Ax\oplus b$. At a key, an entry of $e$ equals one exactly when that triple has two true literals. At an arbitrary assignment it can also indicate an entirely false clause. Odd truth count implies satisfaction. The reverse implication fails.

Choose a matrix $H$ whose rows form a basis for the left null space of $A$. Standard elimination gives this basis by recording the reductions of dependent rows against independent rows. Then $Ax=b\oplus e$ is consistent exactly when $He=Hb$. To find a minimum-weight pattern up to two, check whether $Hb$ is zero, equals one column of $H$, or equals the XOR of two columns. A dictionary suffices for the pair test. Back-substitute one candidate, set nonpivot variables to zero and verify all original clauses. The code selects one minimum pattern. A different pattern or candidate could work. All failures return OPEN.

**A direct counterexample.** Each disjoint pair $(a\vee b\vee c)\wedge(\neg a\vee b\vee c)$ is satisfiable with $b=1$. The two truth counts always have opposite parity, so $t$ copies on $3t$ dials need exactly $t$ exceptions. An upper bound of $O(\log N)$ for this particular distance already fails.

**A distributional bound.** For independent uniform clause signs and any fixed supports of strict triples, the number of exceptions of a fixed assignment has distribution $\mathrm{Bin}(m,1/2)$. Even if we deliberately plant a key and choose each row's signs uniformly from the seven patterns satisfied by that key, its exception probability for any fixed trial assignment is at least $3/7$. Four of eight patterns have even truth count, and excluding one pattern removes at most one of those four. Rows remain independent, conditional on the supports and planted key. For $0<q<p$, a binomial lower-tail bound followed by a union bound over all assignments gives

$$
\Pr[\min_x |Ax\oplus b|\le qm]\le 2^{n-m D_2(q\parallel p)},
$$

$$
D_2(q\parallel p)=q\log_2(q/p)+(1-q)\log_2((1-q)/(1-p)).
$$

For completeness, apply Markov's inequality to $z^X$ for $0<z<1$ and exception count $X$. The probability of $X\le qm$ is bounded by $z^{-qm}(1-p+pz)^m$. Substitute $z=q(1-p)/(p(1-q))$. This covers nonidentical probabilities bounded below by $p$.

At $m=4.26n+O(1)$, the uniform case $(q,p)=(0.20,1/2)$ gives $2^{-0.1845n+O(1)}$ or smaller. The guaranteed-solvable seven-pattern case $(0.15,3/7)$ gives $2^{-0.1066n+O(1)}$ or smaller. The minimum here ranges over **all** assignments. Consequently, with high probability even a working key needs a linear number of parity exceptions in the second model. This model differs from the four-pattern odd construction in Section 3 and the controlled zero-to-three perturbations in the experiments. These probabilities concern random sampling and do not certify the distance of any particular seed.

The number of parity exceptions is not the number of independent Boolean choices. They might themselves have a short description. Brute-force enumeration of all exceptional sets of size at most $k$ costs up to $\sum_{j=0}^k\binom mj$ trials. Even $k=O(\log N)$ here need not give polynomial enumeration. A useful next target would be a discoverable low-dimensional description of the patterns plus a sound way to handle failed candidates and impossible locks.

## 5. Literature and scope

1. E. Ben-Sasson and A. Wigderson, [Short Proofs Are Narrow — Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf), JACM 48 (2001). See Corollary 3.6, Sections 5–6. Width, boundary expansion and the size conversion.
2. N. Eén and A. Biere, [Effective Preprocessing in SAT Through Variable and Clause Elimination](https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf), SAT 2005. Elimination and the cost of resolvents.
3. M. Heule, B. Kiesl and A. Biere, [Strong Extension-Free Proof Systems](https://pubmed.ncbi.nlm.nih.gov/32226181/). More general redundancy rules. The paper's results are outside our lower bound.
4. M. Gwynne and O. Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529). Related hierarchies of unit reasoning. Our specific split budget is defined in Section 2.
5. [CaDiBack](https://drops.dagstuhl.de/opus/volltexte/2023/18465/pdf/LIPIcs-SAT-2023-3.pdf), SAT 2023. Background on finding variables fixed in all models.
6. [Tighter Hard Instances for PPSZ](https://drops.dagstuhl.de/storage/00lipics/lipics-vol080-icalp2017/LIPIcs.ICALP.2017.85/LIPIcs.ICALP.2017.85.pdf), ICALP 2017. Related limits on local implication for uniquely satisfiable formulas. PPSZ is a different algorithm.
7. S. Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf). The general question.
