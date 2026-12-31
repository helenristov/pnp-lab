"""One-sided Feige–Ofek refutation, Theory of Computing 3 (2007), §5, Thm 5.2.

Use every pair of proper input triples with precisely two variables in common.
Clauses can participate repeatedly. With p pairs, imbalance sum d, and r active
variables, it suffices that 2d + r (lambda_max(X) + lambda_max(Y)) < 2p.
We certify strict upper bounds on both eigenvalues in units of 1/256.
This is a sufficient test. Failure says nothing about satisfiability.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import prod

if __package__:
    from .spectral_check import strict_upper
else:
    from spectral_check import strict_upper

SPECTRAL = 'spectral refutation'


def _statistics(triples):
    """Aggregate occurrences by common pair, then by third variable and sign."""
    buckets = defaultdict(Counter)
    for clause in triples:
        a, b, c = sorted(map(abs, clause))
        sign = 1 if prod(clause) > 0 else -1
        for common, third in (((a, b), c), ((a, c), b), ((b, c), a)):
            buckets[common][third, sign] += 1

    # A row participates once per partner with a different third variable.
    degrees = Counter()
    pairs = 0
    y = Counter()
    for (a, b), counts in buckets.items():
        total = sum(counts.values())
        by_third = Counter()
        for (v, _), count in counts.items():
            by_third[v] += count
        for v, count in by_third.items():
            weight = total - count
            degrees[a, b, v] = weight
            pairs += count * weight
        # Every variable pair receives the signed sum over the cross product.
        signs = [(v, counts[v, 1] - counts[v, -1]) for v in sorted(by_third)]
        for (u, su), (v, sv) in combinations(signs, 2):
            y[u, v] += su * sv
    pairs //= 2
    x = Counter()
    bias = Counter()
    for clause in triples:
        a, b, c = sorted(clause, key=abs)
        i, j, k = abs(a), abs(b), abs(c)
        weight = degrees[i, j, k] + degrees[i, k, j] + degrees[j, k, i]
        if not weight:
            continue
        for lit in clause:
            bias[abs(lit)] += weight if lit > 0 else -weight
        for u, v in ((a, b), (a, c), (b, c)):
            x[abs(u), abs(v)] += weight if u * v < 0 else -weight
    return pairs, sum(map(abs, bias.values())), x, y


def _matrix(labels, entries):
    index = {v: i for i, v in enumerate(labels)}
    matrix = [[0] * len(labels) for _ in labels]
    for (u, v), w in entries.items():
        i, j = index[u], index[v]
        matrix[i][j] = matrix[j][i] = w
    return matrix


def _bounds(x, y, budget):
    """Find integer u + v = budget. Increasing u helps X and hurts Y."""
    # A two-coordinate Rayleigh quotient lower-bounds each top eigenvalue.
    lo = 256 * max(max(map(abs, row)) for row in x) + 1
    hi = budget - 256 * max(max(map(abs, row)) for row in y) - 1
    while lo <= hi:
        u = (lo + hi) // 2
        v = budget - u
        ok_x = strict_upper(x, u)
        ok_y = strict_upper(y, v)
        if ok_x and ok_y:
            return u, v
        if not ok_x:
            lo = u + 1
        if not ok_y:
            hi = u - 1
    return None


def spectral_refutation(n, clauses):
    """Prove UNSAT of the original input via a subformula of proper triples."""
    triples = [c for c in clauses if len(c) == 3 and len(set(map(abs, c))) == 3]
    p, d, x, y = _statistics(triples)
    if d >= p:  # Both top eigenvalues are nonnegative, including for zero matrices.
        return None
    labels = sorted({abs(v) for row in triples for v in row})
    # Strict integer form of Theorem 5.2, with delta = d / (6p).
    budget = (512 * (p - d) - 1) // len(labels)
    bounds = _bounds(_matrix(labels, x), _matrix(labels, y), budget)
    if bounds is None:
        return None
    u, v = bounds
    return 'UNSAT', [], {'spectral': dict(version=1, pairs=p, imbalance_sum=d,
                                           u256=u, v256=v)}
