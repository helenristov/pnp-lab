"""Check the symmetry finder and the test-only symmetry repair against brute force.

    python3 solvers/frontier/tests/test_symmetry.py [count]

Linux or WSL with g++. Formulas have at most 12 variables and are built to
be symmetric: a random 3-CNF formula together with its images under a random
renaming (with sign flips) and its powers. Small pigeonhole formulas are
included. Every engine answer must match brute force.
"""
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import pigeonhole_repairs as P  # noqa: E402
import symmetry as S  # noqa: E402


def brute(n, rows):
    for bits in itertools.product((False, True), repeat=n):
        if all(any(bits[abs(x) - 1] == (x > 0) for x in r) for r in rows):
            return "SAT"
    return "UNSAT"


def symmetric_formula(rng):
    n = rng.randint(4, 12)
    m = rng.randint(2, int(4.5 * n))
    base = [tuple(v * rng.choice((1, -1)) for v in rng.sample(range(1, n + 1), min(3, n)))
            for _ in range(m)]
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    signs = [rng.choice((1, -1)) if rng.random() < 0.3 else 1 for _ in range(n)]
    image = lambda x: (perm[abs(x) - 1] * signs[abs(x) - 1]) * (1 if x > 0 else -1)
    rows, layer = set(), [tuple(sorted(c)) for c in base]
    for _ in range(12):                       # close under powers of the renaming
        new = {tuple(sorted(c)) for c in layer} - rows
        if not new:
            break
        rows |= new
        layer = [tuple(image(x) for x in c) for c in new]
    rows = sorted(rows)
    keep = rng.randint(max(1, len(rows) // 3), len(rows))
    return n, rows[:keep] if rng.random() < 0.2 else rows


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    rng = random.Random(20261227)
    opts = P.VARIANTS["symmetry"]
    engines = {"Native": P.build_native(opts), "Unified": P.build_unified(opts)}
    cases = [P.pigeonhole_3cnf(h) for h in (2, 3)] + [symmetric_formula(rng) for _ in range(count)]
    checked = repairs = syms = 0
    for n, rows in cases:
        found, _ = S.find(n, rows)
        clauses = {frozenset(r) for r in rows}
        assert all(S.is_symmetry(p, clauses) for p in found)
        syms += len(found)
        want = brute(n, rows)
        for name, solve in engines.items():
            got = solve(n, rows)
            assert got["status"] == want, (name, n, rows, got["status"], want)
            repairs += got["work"]["symmetry_repairs"]
            checked += 1
    print(f"{checked} answers matched brute force on {len(cases)} formulas; "
          f"{syms} symmetries found and verified; {repairs} symmetry repairs used.")


if __name__ == "__main__":
    main()
