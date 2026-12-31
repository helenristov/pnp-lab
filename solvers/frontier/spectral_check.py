"""Exact verification of Feige–Ofek Theorem 5.2 evidence. No solver imports."""
from collections import defaultdict


def strict_upper(matrix, bound):
    """Is bound * I - 256 * matrix positive definite?

    Check positive leading principal minors via fraction-free elimination.
    Matrices constructed by both callers are symmetric integer matrices.
    No eigenvalue estimate or floating-point tolerance is used.
    """
    if bound <= 0:
        return False
    if not any(any(row) for row in matrix):
        return True
    a = [[-256 * x for x in row] for row in matrix]
    for i, row in enumerate(a):
        row[i] += bound
    prev = 1
    for i, row in enumerate(a):
        pivot = row[i]
        if pivot <= 0:
            return False
        for j in range(i + 1, len(a)):
            target = a[j]
            for k in range(j, len(a)):
                value = target[k] * pivot - row[j] * row[k]
                target[k] = value // prev
        prev = pivot
    return True


def check_spectral(rows, cert):
    """Rebuild both signed matrices directly by matching input occurrences."""
    if not __debug__:
        raise RuntimeError('Spectral certificate checking requires assertions')
    assert type(cert) is dict and set(cert) == {
        'version', 'pairs', 'imbalance_sum', 'u256', 'v256'}, 'bad spectral record'
    assert all(type(t) is int for t in cert.values()) and cert['version'] == 1
    triples = [c for c in rows if len(c) == 3 and len({abs(v) for v in c}) == 3]
    names = sorted({abs(l) for c in triples for l in c})
    k = len(names)
    p, d, u, v = (cert[t] for t in ('pairs', 'imbalance_sum', 'u256', 'v256'))
    assert k and 0 < p <= len(triples) * (len(triples) - 1) // 2
    assert d >= 0 and u > 0 and v > 0 and 512*d + k*(u+v) < 512*p, 'spectral threshold'
    ids = {a: j for j, a in enumerate(names)}
    prior = defaultdict(list)
    y = [[0]*k for _ in range(k)]
    x = [[0]*k for _ in range(k)]
    weights = [0]*len(triples)
    for j, c in enumerate(triples):
        negative = sum(l < 0 for l in c)
        for i, lit in enumerate(c):
            shared = frozenset(abs(t) for t in c if t != lit)
            a = ids[abs(lit)]
            for b, neg, h in prior[shared]:
                if a == b:
                    continue  # Same support, not a match on precisely two names.
                sign = -1 if (negative + neg) % 2 else 1
                y[a][b] += sign
                y[b][a] += sign
                weights[h] += 1
                weights[j] += 1
            prior[shared].append((a, negative, j))
    assert sum(weights) == 2*p, 'pair multiplicity'
    imbalance = [0]*k
    for w, clause in zip(weights, triples):
        for j, lit in enumerate(clause):
            i = ids[abs(lit)]
            imbalance[i] += w if lit > 0 else -w
            for other in clause[:j]:
                h = ids[abs(other)]
                sign = w if (lit > 0) != (other > 0) else -w
                x[i][h] += sign
                x[h][i] += sign
    assert sum(map(abs, imbalance)) == d, 'literal imbalance'
    assert strict_upper(x, u) and strict_upper(y, v), 'invalid spectral bound'
