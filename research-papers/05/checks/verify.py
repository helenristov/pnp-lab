"""Fixed-cardinality spectrum. Python 3.10+, standard library only.

Enumerate labelled nonempty subsets for n=1..4. A separate check evaluates
only the fixed Boolean examples described in CHECKS.md. There are no inputs.
"""
from collections import Counter
from math import comb


def dimension(space):
    size = len(space)
    assert 0 in space and size & (size - 1) == 0
    return size.bit_length() - 1


def dimensions(S, universe):
    """Compute dimensions by explicit binary spans and translations."""
    anchor = min(S)
    directions = {0}
    for x in S:
        difference = x ^ anchor
        directions |= {y ^ difference for y in directions}
    periods = {v for v in universe if {x ^ v for x in S} == S}
    assert periods <= directions
    assert len(S) % len(periods) == 0
    return dimension(directions), dimension(periods)


def predicted(n, M, b):
    if b == 0:
        return M & (M - 1) == 0
    if b == 1:
        return False
    valuation = (M & -M).bit_length() - 1
    for u in range(1 + min(valuation, n - b)):
        m = M >> u
        assert m << u == M
        if b + 1 <= m <= (1 << b) - 1 and m != (1 << b) - 2:
            return True
    return False


def census():
    print("n M  attained b:frequency")
    total = pairs = comparisons = positive = 0
    for n in range(1, 5):
        universe = range(1 << n)
        counts = Counter()
        for mask in range(1, 1 << len(universe)):
            S = {x for x in universe if mask >> x & 1}
            h, u = dimensions(S, universe)
            counts[len(S), h-u] += 1
        assert sum(counts.values()) == (1 << len(universe)) - 1
        total += sum(counts.values())
        for M in range(1, len(universe) + 1):
            pairs += 1
            frequencies = [counts[M, b] for b in range(n + 1)]
            assert sum(frequencies) == comb(len(universe), M)
            for b, number in enumerate(frequencies):
                comparisons += 1
                positive += (number > 0)
                assert (number > 0) == predicted(n, M, b), (n, M, b, number)
            print(n, M, " ".join(f"{b}:{c}" for b,c in enumerate(frequencies) if c))
    assert total == 65808 and pairs == 30 and comparisons == 128
    print("Subsets", total, "size classes", pairs, "triples checked", comparisons)
    print("Attainable triples", positive, "unattainable triples", comparisons - positive)


def fixed_examples():
    # Variable x_i is bit i-1. Signed literals are written out directly.
    print("n  core M,b  with opposite sign M,b")
    for n in range(3, 11):
        universe = range(1 << n)
        core = {x for x in universe if all(
            (x & 1) or (x & 2) or (x & (1 << i)) for i in range(2,n))}
        augmented = {x for x in core if (x & 1) or (x & 2) or not (x & 4)}
        assert len(core) == 3*(1 << (n-2)) + 1
        assert len(augmented) == 3*(1 << (n-2))
        assert core - augmented == {(1 << n) - 4}
        h,u = dimensions(core, universe)
        h2,u2 = dimensions(augmented, universe)
        assert (h,u) == (n,0) and (h2,u2) == (n,n-2)
        print(n, len(core), h-u, len(augmented), h2-u2)

    # (x1 or x2 or x3) and (not x1 or x4 or x5)
    S5 = {x for x in range(32) if ((x & 1) or (x & 2) or (x & 4))
          and (not (x & 1) or (x & 8) or (x & 16))}
    # (x1 or x2 or x3) and (x4 or x5 or x6)
    S6 = {x for x in range(64) if ((x & 1) or (x & 2) or (x & 4))
          and ((x & 8) or (x & 16) or (x & 32))}
    for n,S,M in [(5,S5,24), (6,S6,49)]:
        h,u = dimensions(S, range(1 << n))
        assert len(S) == M and (h,u) == (n,0)
        print("Two-clause example: n =", n, "M =", M, "b =", h-u)

    # All supports contain x1, and their intersection is exactly {x1}.
    print("Connected family without a common signed pair: n h M b")
    for n in range(6, 11):
        universe = range(1 << n)
        basic = [{1,2,i} for i in range(3,n-1)] + [{1,n-1,n}]
        base = {x for x in universe
                if all((x & 1) or (x & 2) or (x & (1 << i)) for i in range(2,n-2))
                and ((x & 1) or (x & (1 << (n-2))) or (x & (1 << (n-1))))}
        for h in range(4):
            # Add zero, one or both positive end clauses. At h=0 add the
            # opposite sign on x3 as well, eliminating the last exceptional row.
            extra = (n-1,n)[:min(2,3-h)]
            supports = basic + [{1,2,i} for i in extra]
            S = {x for x in base if all(
                (x & 1) or (x & 2) or (x & (1 << (i-1))) for i in extra)}
            if h == 0:
                supports.append({1,2,3})
                S = {x for x in S if (x & 1) or (x & 2) or not (x & 4)}
            assert set.intersection(*supports) == {1}
            assert set.union(*supports) == set(range(1,n+1))
            assert sum((x & 3) == 0 for x in S) == h
            hull,periods = dimensions(S, universe)
            assert len(S) == 11*(1 << (n-4)) + h
            assert (hull,periods) == (n,n-4 if h==0 else 0)
            print(n, h, len(S), hull-periods)

    # Two fixed clause lists with the same cardinality as h=0 above.
    # Each graph edge (i,j) specifies the clause (x1 OR xi OR xj).
    graphs = [
        (6, [(2,3),(3,4),(4,5),(5,2),(2,6)], 12, 44),
        (7, [(2,3),(2,4),(2,5),(3,6),(3,7)], 24, 88),
    ]
    print("Graph examples at h=0 cardinality: n x1-zero M b")
    for n,edges,expected_zero,expected_size in graphs:
        universe = range(1 << n)
        supports = [{1,i,j} for i,j in edges]
        assert set.intersection(*supports) == {1}
        assert set.union(*supports) == set(range(1,n+1))
        S = {x for x in universe if all(
            (x & 1) or (x & (1 << (i-1))) or (x & (1 << (j-1))) for i,j in edges)}
        zero = sum((x & 1) == 0 for x in S)
        assert zero == expected_zero and len(S)-zero == 1 << (n-1)
        assert len(S) == expected_size == 11*(1 << (n-4))
        hull,periods = dimensions(S, universe)
        assert (hull,periods) == (n,0)
        print(n, zero, len(S), hull-periods)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or -OO to enable assertions.")
    census()
    fixed_examples()
    print("PASS")
