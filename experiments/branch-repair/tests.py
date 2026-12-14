"""Exact small tests of the solver, the stopping example and the worked traces."""
from itertools import product
from random import Random
from pathlib import Path
from solver import solve, read
from audit import all_cubes, masks, check, count
from experiment import CONFIG, cases

HERE = Path(__file__).resolve().parent
MODES = tuple(CONFIG.values())


def ring(k):
    assert k >= 3
    clauses = []
    for j in range(k):
        a, b, c = j + 1, (j + 1) % k + 1, (j + 2) % k + 1
        clauses.extend([(-a, b, c), (-a, b, -c)])
    return k + 2, clauses + [(1, k + 1, k + 2), (-1, k + 1, k + 2)]


def brute(n, rows):
    return {bits for bits in product((False, True), repeat=n)
            if all(any(bits[abs(v) - 1] == (v > 0) for v in row) for row in rows)}


def compare(n, rows):
    models = brute(n, rows)
    cubes = list(all_cubes(rows))
    assert count(n, cubes) == len(models)
    rules = list(map(masks, rows))
    for mode, level, cap in MODES:
        r = solve(n, rows, mode=mode, level=level, cap=cap)
        check(n, rules, cubes, r)
        if r["status"] == "SAT":
            assert tuple(c == "1" for c in r["key"]) in models
        if r["status"] == "UNSAT":
            assert not models


def tests():
    for n, f in [(0, []), (0, [()]), (3, [(1,), (-1,)]), (3, [(2,), (-2, 1)])]:
        compare(n, f)
    # All subsets of the eight signed distinct-variable ternary clauses.
    triples = [(a, b, c) for a in (-1, 1) for b in (-2, 2) for c in (-3, 3)]
    for mask in range(256):
        compare(3, [c for i, c in enumerate(triples) if mask >> i & 1])
    rng = Random(1277)
    for _ in range(400):
        n = rng.randint(3, 8)
        f = [tuple(rng.choice((-1, 1)) * i
                   for i in rng.sample(range(1, n + 1), rng.choice((1, 2, 3, 3, 3, 3))))
             for _ in range(rng.randint(0, 5 * n))]
        compare(n, f)
    print("Passed 660 small comparisons, each in seven configurations.")
    for size in (3, 6, 12, 32, 64):
        n, rows = ring(size)
        assert solve(n, rows, mode="control")["status"] == "UNKNOWN"
        r = solve(n, rows)
        assert r["trace"][0] == dict(action="repair", seed=-1,
                                    values=list(range(-1, -size - 1, -1)))
        assert r["key"] == "0" * size + "01"
        if size > 5:
            alt = solve(n, rows, cap=5)
            assert alt["status"] == "SAT" and len(alt["trace"][0]["values"]) == 2
        if size == 6:
            assert read(HERE / "examples/ring6.cnf") == (n, rows)
            assert len(brute(n, rows)) == 6
    n, rows = read(HERE / "examples/three.cnf")
    assert n == 3 and len(brute(n, rows)) == 6
    assert solve(n, rows)["status"] == "UNKNOWN"
    for group, seed, n, ident, f in cases():
        if group == "selected" and n == 24 and ident == 100:
            assert read(HERE / "examples/case24-100.cnf") == (n, f)
            assert solve(n, f, cap=5)["status"] == "UNKNOWN"
            r = solve(n, f)
            assert r["status"] == "SAT" and len(r["trace"][1]["values"]) == 20
            break
    else:
        raise AssertionError("Missing case 24/100")
    print("Passed both worked cases, the ring family and the three-variable limit.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O.")
    tests()
