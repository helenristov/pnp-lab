"""Seeded generators for the formula families used in tests and measurements.

Each generator returns (n, rows) with 3-literal rows over distinct variables
unless stated, then hides structure with a random renaming and shuffle.
"""
import random


def _hide(n, rows, rng, flip=True):
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    sign = {v: (rng.choice((1, -1)) if flip else 1) for v in range(1, n + 1)}
    out = [tuple(sign[abs(x)] * perm[abs(x) - 1] * (1 if x > 0 else -1) for x in r) for r in rows]
    rng.shuffle(out)
    return [tuple(rng.sample(r, len(r))) for r in out]


def _triple(n, rng, pool=None):
    vs = rng.sample(pool or range(1, n + 1), 3)
    return vs


def random_3sat(n, ratio, seed):
    rng = random.Random(seed)
    rows = [tuple(v * rng.choice((1, -1)) for v in _triple(n, rng)) for _ in range(round(ratio * n))]
    return n, rows


def hidden_horn(n, ratio, seed, units=0.06):
    """Horn 3-clauses (at most one positive literal) plus a few positive units,
    then every variable's sign is randomly flipped: renamable Horn."""
    rng = random.Random(seed)
    rows = []
    for _ in range(round(ratio * n)):
        a, b, c = _triple(n, rng)
        rows.append((-a, -b, c) if rng.random() < 0.7 else (-a, -b, -c))
    rows += [(v,) for v in rng.sample(range(1, n + 1), max(1, round(units * n)))]
    return n, _hide(n, rows, rng)


def xor_3sat(n, density, seed):
    """Random 3-XOR equations, each written as its four 3-clauses."""
    rng = random.Random(seed)
    rows = []
    for _ in range(round(density * n)):
        vs = _triple(n, rng)
        rhs = rng.getrandbits(1)
        for s in range(8):
            signs = [(s >> i) & 1 for i in range(3)]       # 1 means negated
            # The clause with negation set N excludes the point N, whose parity
            # is |N| mod 2. Keep clauses that exclude the wrong parity.
            if sum(signs) % 2 != rhs:
                rows.append(tuple(-v if neg else v for v, neg in zip(vs, signs)))
    return n, _hide(n, rows, rng, flip=False)


def banded_3sat(n, ratio, band, seed):
    """Random 3-clauses whose variables lie within a window of `band`:
    small treewidth, hard for local reasoning, easy for elimination."""
    rng = random.Random(seed)
    rows = []
    for _ in range(round(ratio * n)):
        start = rng.randint(1, n - band + 1)
        vs = rng.sample(range(start, start + band), 3)
        rows.append(tuple(v * rng.choice((1, -1)) for v in vs))
    return n, _hide(n, rows, rng)


def sparse_3sat(n, ratio, seed):
    """Random 3-SAT below the matching threshold (ratio < 1)."""
    return random_3sat(n, ratio, seed)


def mixture(parts, seed):
    """Disjoint union of several (n, rows) formulas, renamed and shuffled."""
    rng = random.Random(seed)
    rows, offset = [], 0
    for n, r in parts:
        rows += [tuple((abs(x) + offset) * (1 if x > 0 else -1) for x in row) for row in r]
        offset += n
    return offset, _hide(offset, rows, rng, flip=False)


def mixed(n_each, seed):
    """One block each of hidden Horn, XOR and banded 3-SAT: no single
    recognizer accepts the whole formula, but each component is tractable."""
    return mixture([hidden_horn(n_each, 3.0, seed), xor_3sat(n_each, 0.7, seed + 1),
                    banded_3sat(n_each, 4.2, 8, seed + 2)], seed + 3)


def pigeonhole(holes):
    """PHP(holes+1, holes): unsatisfiable, exponential for resolution."""
    p = holes + 1
    var = lambda i, j: i * holes + j + 1
    rows = [tuple(var(i, j) for j in range(holes)) for i in range(p)]
    rows += [(-var(i, j), -var(k, j)) for j in range(holes)
             for i in range(p) for k in range(i + 1, p)]
    return p * holes, rows
