"""Finite checks for the Note 17 paper, using only the standard library.

All Boolean checks are fixed truth tables or supplied proof steps.
There is no instance loader, proof search or general solver.
"""
from fractions import Fraction as Q
from itertools import product
from math import comb, factorial


def constants():
    # The first omitted exponential term is 1/11!. Each later ratio is <= 1/12.
    e_lo = sum(Q(1, factorial(j)) for j in range(11))
    e_hi = e_lo + Q(12, 11) / factorial(11)
    assert Q(2718281, 10**6) < e_lo < e_hi < Q(2718282, 10**6)
    # ln(2) = 2 atanh(1/3). Replace each omitted denominator by the first.
    z, terms = Q(1, 3), 8
    log_lo = sum(2 * z**(2*j+1) / (2*j+1) for j in range(terms))
    log_hi = log_lo + 2*z**(2*terms+1) / ((2*terms+1)*(1-z*z))
    assert Q(693147, 10**6) < log_lo < log_hi < Q(693148, 10**6) < Q(15, 16)
    print("Rational enclosures: 2.718281 < e < 2.718282, 0.693147 < ln(2) < 0.693148")

    # Take fourth powers to avoid nonintegral exponent arithmetic.
    factor = 36 * Q(7, 4)**3
    assert 3018**4 < factor**4 * e_lo**11 < factor**4 * e_hi**11 < 3019**4 < 4096**4
    assert 4096**4 * Q(1, 2**56) == Q(1, 4)**4
    owner = 2 * comb(8, 6) * 2**6
    assert owner == 3584 and Q(owner, 8**5) == Q(7, 64)
    assert Q(7, 64)*e_hi < Q(3, 10)
    print("Expansion factor in (3018,3019), cutoff bracket 1/4, owner coefficient 3584")
    mode_bound(e_lo, e_hi)
    p = Q(1, 8)
    odd = 3*p*(1-p)**2 + p**3
    assert odd == Q(37, 128)
    assert odd - Q(3, 100) == Q(829, 3200) > Q(1, 4)
    assert 20 * Q(3, 4) * Q(1, 16) == Q(15, 16)
    print("Odd-hit probability 37/128, lower bound at n=100 of 829/3200, exponent 15/16")

    K = sum(432**k for k in range(2, 6))
    assert K == 15080828832000
    assert Q(10*K, 100*K) == Q(1, 10)
    assert Q(50*K, 100*K) == Q(1, 2)
    print("Cycle sum bound K =", K, "and 100K =", 100*K)


def mode_bound(e_lo, e_hi):
    # One of two constant modes charges each nonexternal row in its
    # falsified type. The copy mode charges (1 + nonexternal count)/2
    # across both types, independently of the identity and sign of the copy.
    # Check the binomial expansions at five rational square roots of u.
    for k in (3, 4, 5, 10, 100):
        root = Q(1, k)
        u = root*root
        p = 2*u
        def moment(n, scale):
            return sum(comb(n,j)*(p*scale)**j*(1-p)**(n-j)
                       for j in range(n+1))
        assert moment(8, 1/u) == (3-2*u)**8
        assert moment(16, 1/root) == (1+2*root-2*u)**16

    # For a=lambda-1 the derivative of u^a (3-2u)^8 has the sign
    # of a*(3-2u)-16u. The second term is increasing since a>1/2
    # and the derivative of 1+2sqrt(u)-2u is positive up to 1/8.
    u = Q(1,8)
    lam = Q(59,10)
    for a in (lam-1, Q(4)):
        assert a*(3-2*u)-16*u > 0 and a > Q(1,2) and u < Q(1,4)
    # At u=1/8 the bracket equals e*(1/8)^(49/10) times
    # [2*(11/4)^8 + 2*sqrt(2)*(3/4 + sqrt(2)/2)^16].
    r_lo = Q(1414213562373, 10**12)
    r_hi = Q(1414213562374, 10**12)
    assert r_lo**2 < 2 < r_hi**2
    def tenth(e, r):
        total = 2*Q(11,4)**8 + 2*r*(Q(3,4)+r/2)**16
        return (e*total)**10 * u**49
    assert (Q(7873836,10**7)**10 < tenth(e_lo,r_lo)
            < tenth(e_hi,r_hi) < Q(7873837,10**7)**10)
    print("Three-mode bracket at lambda=59/10, u=1/8 lies in (0.7873836,0.7873837)")

    # At lambda=5 both terms are bounded by constants times u^(7/2).
    # For u<=10/sqrt(n) this gives a uniform O(n^(-7/4)) bound.
    assert Q(3,4)+r_hi/2 < Q(3,2)
    assert e_hi*(2*3**8+Q(3,2)**16) < 38000
    assert 8-5-1 == 2 and 8-lam-Q(1,10) == 2 and 8-lam == Q(21,10)
    print("Small-set bracket at lambda=5 is below 38000 u^(7/2)")
    print("Strict loss thresholds give >2s after deletion and >21s/10 without deletion")


def pair_charges():
    # Label three surviving variables by 0,1,2. Each old row contributing
    # to their common triple retains one unordered pair from that triple.
    # Distinct row indices label distinct vertices of the incidence graph.
    pairs = ((0,1), (1,2), (0,2))
    four = six = 0
    for records in product(pairs, repeat=3):
        if len(set(records)) < 3:
            i,j = next((i,j) for j in range(3) for i in range(j)
                       if records[i]==records[j])
            a,b = records[i]
            assert i != j and a != b and {a,b} <= set(records[j])
            four += 1
        else:
            # The cycle is 0, i, 1, j, 2, k, 0.
            i,j,k = (records.index(p) for p in pairs)
            assert len({i,j,k})==3
            assert all(a in records[row] and b in records[row]
                       for a,row,b in ((0,i,1),(1,j,2),(2,k,0)))
            six += 1
    assert (four,six) == (21,6)
    print("Three pair charges on one triple: 21 repeated-pair cases, 6 six-cycle cases")


def finite_counts():
    # The row probabilities are computed from the sampling spaces in the paper.
    count = 0
    for n in range(3, 33):
        ordered = (n-1)*(n-2)
        extra = comb(n, 3)
        # Pair incidence counts for an owner in the pair, an outside owner,
        # and an unowned row, respectively.
        total = (32*Q(2*(n-2), ordered) + 16*(n-2)*Q(2, ordered)
                 + 20*n*Q(n-2, extra))
        assert total == Q(216, n-1)
        for r in range(1, n+1):
            owned = Q((r-1)*(r-2), ordered)
            unowned = Q(comb(r,3), extra)
            assert 16*r*owned + 20*n*unowned <= Q(36*r**3, n*n)
            count += 1
    assert count == 525
    print("Pair-incidence identities for n=3..32 and", count, "support count inequalities")

    # 3t >= 2v-b, strict v > 7t/4, and v >= 2t+1 for incidence forests.
    boundary = []
    for t in range(2, 12):
        v_min = 7*t//4 + 1
        if t <= 5:
            v_min = max(v_min, 2*t+1)
        b_min = 2*v_min-3*t
        assert b_min > 3 and 2*b_min > t
        boundary.append(b_min)
    print("Boundary lower bounds for t=2..11:", *boundary)
    # A sign pattern uses 1 for a positive literal and 0 for a negative one.
    patterns = list(product((0,1), repeat=3))
    odd = [s for s in patterns if sum(s)%2]
    assert len(odd) == 4
    for hits in patterns:
        values = tuple(1-h for h in hits)
        wrong = [s for s in odd if all(x != sign for x,sign in zip(values,s))]
        assert wrong == ([hits] if sum(hits)%2 else [])
    print("All 8 hit patterns checked against the 4 permitted signings")


def owner_cases():
    # This local fixture concerns one owner and four external rows.
    # It does not claim that the full random-family hypotheses hold at n=9.
    A = [(1,-2,-3), (1,-4,-5)]
    B = [(-1,6,-7), (-1,8,-9)]
    rows = A + B
    supports = {frozenset(map(abs,c)) for c in rows}
    assert len(supports) == 4
    assert all(len(s & t) == 1 for s in supports for t in supports if s != t)
    # x1 <- 0 leaves the two A tails, x1 <- 1 leaves the two B tails.
    for value in (0,1):
        tails = [c[1:] for c in rows if int(c[0] > 0) != value]
        assert tails == [c[1:] for c in (A if value == 0 else B)]
        assert all(len(set(map(abs,t))) == 2 for t in tails)
        assert len({frozenset(map(abs,t)) for t in tails}) == 2
    # For a signed copy, one row of each type avoids the source variable.
    for j,sign in product(range(2,10), (-1,1)):
        new_supports = set()
        for group in (A,B):
            available = [c for c in group if j not in map(abs,c[1:])]
            assert available
            for c in available:
                image = (c[0]*sign*j,) + c[1:]
                support = frozenset(map(abs,image))
                assert len(support) == 3 and support not in supports
                new_supports.add(support)
        assert len(new_supports) >= 3
    print("Four disjoint partner pairs: 2 constants and 16 signed copies checked")
    print("Distinct new supports per constant >= 2 and per signed copy >= 3")
    # Distinguish two separate witnesses from one common witness.
    separate = [(3,0),(0,3)]
    assert all(any(row[k] >= 3 for row in separate) for k in (0,1))
    assert not any(min(row) >= 3 for row in separate)
    robust = (3,3)
    assert all(min(robust[0]-a, robust[1]-b) >= 2 for a,b in [(0,0),(1,0),(0,1)])
    print("Separate witnesses need not coincide; one deletion preserves (3,3) at level 2")


def proof_fixtures():
    # Check only the displayed resolution steps with their specified pivots.
    # Each signed integer denotes a literal, and duplicate literals are merged.
    def line(left, right, pivot, expected):
        assert pivot in left and -pivot in right
        actual = (set(left)-{pivot}) | (set(right)-{-pivot})
        assert actual == set(expected) and not actual.intersection(-x for x in actual)

    C, D = (1,2,3), (1,-2,-4)
    assert set(map(abs,C)) & set(map(abs,D)) == {1,2}
    line(C, D, 2, (1,3,-4))
    for x,y,z,w in product((False,True), repeat=4):
        original = (x or y or z) and (x or not y or not w)
        image = (x or not w or z) and (x or w or not w)
        assert image == (x or z or not w)
        assert not original or image
    print("Shared-pair example: 16 assignments, one resolution step for y <- not w")

    # Fixed seven clauses on x,y,z. The only omitted sign pattern is ---.
    P,Q1,R,T = (1,2,3),(1,2,-3),(1,-2,3),(1,-2,-3)
    U,V,W = (-1,2,3),(-1,2,-3),(-1,-2,3)
    table = []
    for row in product((0,1), repeat=3):
        if all(any(row[abs(t)-1] == int(t>0) for t in c) for c in (P,Q1,R,T,U,V,W)):
            table.append(row)
    assert table == [(1,1,1)]
    line(P,Q1,3,(1,2))
    line(R,T,3,(1,-2))
    line((1,2),(1,-2),2,(1,))
    for clause in (U,V,W):
        line((1,),clause,1,clause[1:])
    assert 1 <= 9//8
    print("Seven signings: unique 111; 3 inferences for x, 6 total for x <- 1")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please enable assertions by omitting -O and -OO.")
    constants()
    finite_counts()
    owner_cases()
    pair_charges()
    proof_fixtures()
    print("PASS")
