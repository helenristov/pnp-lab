# What grows with the input?

Let n be the number of variables, m the number of clauses and N the bit count of the canonical DIMACS encoding. In this study all clauses have three distinct variables. For each of the three fixed targets C, let k_C be the minimum number of variable names whose deletion from every clause leaves the entire formula in C. Write k for the minimum of the three values. The cutoff q is the greatest integer with 2^q ≤ N², equivalently floor(2 log₂ N). The factor two is an explicit study convention.

A family with k = O(log N) admits the stated fixed-class guarantee. Here we test that premise. None of the following results is a lower bound on the time needed to decide satisfiability, or on every kind of backdoor. In particular the 100% Adaptive Frontier benchmark result concerns verified outcomes on a specified finite dataset.

## Mixed controls

The graph has n edges and 2n/3 vertices of degree three. Each vertex contributes the four clauses excluding the wrong parity on its three edges. Each pair of variables in this block occurs with all four pairs of signs. A 2-CNF deletion must touch every vertex. A Horn deletion must remove at least two edges per vertex, since two retained variables occur together positively in some clause. Both occur together negatively in another clause, giving the dual Horn bound. Each deleted edge contributes to exactly two vertices. Thus

- k_2CNF ≥ n/3
- k_Horn and k_dualHorn ≥ 2n/3.

Additional clauses only impose further restrictions. The graph contributes 8n/3 clauses, and the added clauses number floor(7n/4). Thus m ≤ 53n/12 and N = O(n log n). No fixed multiple of log N bounds k over this construction.

For a concrete sufficient size, let d be the decimal digit count of n. For n ≥ 96, d ≤ n/32. This holds at 96, 100 and every later power of ten, and between adjacent decimal breakpoints the right side increases. A clause uses at most 3d + 8 bytes including signs, spaces, the zero and line feed. The header has at most 2d + 9 bytes, hence at most n. Therefore

    N ≤ 8[n + (53n/12)(3n/32 + 8)] ≤ 7n²    for n ≥ 96.

At 96, 7n² = 64,512 < 2^16, giving q ≤ 31 < 32 = n/3. The derivative of n/3 − 2 log₂(7n²) is 1/3 − 4/(n ln 2), positive throughout this range. Every admissible size from 96 onwards therefore fails. The 40 observed failures at 72 and 84 are separate finite results. The size 96 is sufficient and is not claimed to be optimal.

## Uniform random 3-SAT

Assume independent uniform triples of distinct variables, with independent fair signs. Let 4n ≤ m ≤ Cn for a fixed constant C. This models the [SATLIB unforced sampling rule](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html) as size increases. No finite archive is assumed to be the entire distribution.

Fix a target and a deletion set B of at most n/12 variables. A clause intersects B with probability at most 3|B|/n ≤ 1/4. If disjoint, the clause violates 2-CNF and has probability 1/2 of meeting either specified Horn target. Even if every intersecting clause passes, a single clause succeeds with probability at most 5/8. Independence across clauses and a union bound over no more than 2^n sets and three targets give

    Pr(k ≤ n/12) ≤ 3 · 2^n · (5/8)^m ≤ 3 · [2(5/8)^4]^n.

The base is less than one. The estimate therefore tends to zero exponentially. As N = O(n log n), each fixed multiple of log N is eventually smaller than n/12. In fact k is linear with high probability, since deleting all n variables always suffices.

**Conditioning only on SAT.** One fixed truth assignment satisfies all clauses with probability (7/8)^m, a lower bound for Pr(SAT). Dividing the preceding probability upper bound by this lower bound gives at most 3 · [2(5/7)^4]^n, again exponentially small.

**Conditioning only on UNSAT.** There are M = 8 times the binomial coefficient of n choose 3 possible signed triples. Prescribing the first eight clauses to list the eight signs on one fixed triple in fixed order forces UNSAT and has probability M^(-8). The conditional bound loses at most a polynomial factor M^8, so it still tends to zero exponentially.

These hypotheses do not address extra selection by solver failure. The branch-repair generator samples distinct signed clauses without replacement at m = 4n. The unconditional calculation still works. If a fraction f of the pool is acceptable for a fixed set and target, successive draws after successes have conditional probability at most f of further success. The old solver's UNKNOWN filter was also applied to the branch-repair cohort. No separate distributional conclusion about that filtered subset is asserted.

## The signed projective pair S and U

The original stress generator uses the nonzero vectors of the binary vector space of dimension five. Each pair of distinct nonzero labels x,y lies on exactly one line {x,y,x XOR y}. Each of the 155 lines gets one signed clause. S and U differ at just one sign. The six new comparison cases extend the dimension to six, seven and eight and use the same seed and the same sign flip. Their names refer to the pattern only. The separate hidden-links generator with seed 17455 uses different signs and is not part of this extension.

**Deterministic 2-CNF value.** Put n = 2^d − 1. The retained variables A cannot contain a complete line. For any a in a nonempty A, the translate a XOR A is disjoint from A, since an intersection would give either the zero vector in A or a line in A. Hence 2|A| ≤ n + 1. Conversely, keeping all vectors with a leading one leaves no complete line. Thus k_2CNF = (n − 1)/2 for every signing. This bound does not cover all targets for arbitrary signs. With every literal negative the formula is Horn.

**An additional conditional result for random signs.** If all signs are independent and fair, the same value is the minimum across all three targets with probability tending to one. For any fixed retained set of size at least s = (n + 1)/2, at least s(s − 1)/6 different lines contain two retained variables. This follows by counting pairs, with at most three pairs per line. Choose one such pair on each line without inspecting signs. A Horn remainder requires that no chosen pair is simultaneously positive, and a dual Horn remainder requires that no chosen pair is simultaneously negative. For either fixed target the probability is at most (3/4) raised to the number of selected lines. A union bound over both targets and all subsets gives at most

    2^(n+1) · (3/4)^[s(s−1)/6].

This tends to zero. Outside this event neither Horn target can retain even s variables, while 2-CNF can retain exactly s. This is a distributional statement about independent signs. A specific fixed pseudorandom seed does not meet the independence hypothesis as a sequence of deterministic outputs. For the six new seeded examples, direct integer witnesses or disjoint pairs settle the selected cutoff at each tested size.

## Triangle expansions

The repository expansion uses variables for the edges of a complete graph on r vertices. Write v for the number of edges and T for the number of triangles. Each triangle has one parity block, each edge belongs to r − 2 triangles, and 3T = v(r − 2). Every block must lose one variable for 2-CNF or two for either Horn target. Hence the lower bounds are v/3 and 2v/3, respectively. Here r = 32, v = 496, T = 4,960, giving ceilings of 166 and 331 against a budget of 42. These are lower bounds, with no claim of tightness. In the analogous growing construction the triangle clauses and base projective clauses use polynomially many bits, so any fixed logarithmic bound eventually fails.
