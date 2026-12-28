"""Check the zero-node theorem for parity formulas on Native-SCC.

    python3 research-notes/xor-zero-nodes/verify.py [count]

Linux or WSL with g++ (Native compiles on first use). Generates random
parity formulas (see README.md) with 3 to 256 variables, mostly 3-variable
equations plus some 1- and 2-variable ones, at densities on both sides of
the satisfiability threshold. For each one it checks:

  * the hypothesis of the theorem holds (each support carries exactly the
    clauses of one or both parity equations);
  * Native-SCC's answer matches an independent Gaussian elimination;
  * every SAT key satisfies every clause;
  * Native-SCC reports zero search nodes.

Control: the same formulas with one clause removed from one equation, which
breaks the hypothesis. Nothing is claimed for them; the script reports how
often Native-SCC then needs search.
"""
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "solvers" / "scc"))
from native_scc import NativeSCC  # noqa: E402


def clauses_of(support, rhs):
    """The CNF clauses of XOR(support) = rhs: one per falsifying assignment."""
    rows = []
    for bits in itertools.product((0, 1), repeat=len(support)):
        if sum(bits) % 2 != rhs:              # this assignment violates the equation
            rows.append(tuple(-v if b else v for v, b in zip(support, bits)))
    return rows


def parity_formula(rng, n, m):
    eqs = []
    for _ in range(m):
        k = rng.choices((1, 2, 3), weights=(1, 4, 45))[0] if n >= 3 else 1
        eqs.append((tuple(sorted(rng.sample(range(1, n + 1), k))), rng.randint(0, 1)))
    rows = [c for s, b in eqs for c in clauses_of(s, b)]
    rng.shuffle(rows)
    return eqs, [tuple(rng.sample(r, len(r))) for r in rows]


def hypothesis(rows):
    """Every support's clause set is exactly one or both parity equations."""
    by = {}
    for r in rows:
        s = tuple(sorted(abs(x) for x in r))
        by.setdefault(s, set()).add(frozenset(r))
    for s, cs in by.items():
        groups = [{frozenset(c) for c in clauses_of(s, b)} for b in (0, 1)]
        if cs not in (groups[0], groups[1], groups[0] | groups[1]):
            return False
    return True


def gauss(n, eqs):
    """Independent GF(2) elimination: True if the equations are consistent."""
    basis = {}
    for s, b in eqs:
        row = sum(1 << v for v in s) | (b << (n + 1))
        mask = (1 << (n + 1)) - 1
        while row & mask:
            top = (row & mask).bit_length() - 1
            if top not in basis:
                basis[top] = row
                break
            row ^= basis[top]
        else:
            if row:                       # 0 = 1
                return False
    return True


def satisfies(rows, key):
    return all(any((key[abs(x) - 1] == "1") == (x > 0) for x in r) for r in rows)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rng = random.Random(20261227)
    solver = NativeSCC()
    stats = dict(formulas=0, sat=0, unsat=0, certified=0, engine=0, nonzero=0,
                 control=0, control_search=0, control_max_nodes=0)
    for i in range(count):
        n = rng.choice((3, 5, 8, 12, 20, 40, 64, 100, 150, 200, 256))
        m = max(1, int(n * rng.choice((0.3, 0.6, 0.8, 0.9, 1.0, 1.1, 1.5))))
        eqs, rows = parity_formula(rng, n, m)
        assert hypothesis(rows)
        want = "SAT" if gauss(n, eqs) else "UNSAT"
        got = solver.solve(n, rows)
        assert got["status"] == want, (i, n, m, got["status"], want)
        if want == "SAT":
            assert satisfies(rows, got["key"])
        stats["sat" if want == "SAT" else "unsat"] += 1
        stats["certified" if "two_sat" in got or "coverage" in got else "engine"] += 1
        stats["nonzero"] += got["nodes"] != 0
        stats["formulas"] += 1

        # Control: break one equation by removing one of its clauses.
        if len(rows) > 1:
            broken = list(rows)
            del broken[rng.randrange(len(broken))]
            c = solver.solve(n, broken)
            if c["status"] == "SAT":
                assert satisfies(broken, c["key"])
            stats["control"] += 1
            stats["control_search"] += c["nodes"] != 0
            stats["control_max_nodes"] = max(stats["control_max_nodes"], c["nodes"])
    print(stats)
    assert stats["nonzero"] == 0
    print(f"{stats['formulas']} parity formulas ({stats['sat']} SAT, {stats['unsat']} UNSAT): "
          f"all answers correct, all with 0 search nodes "
          f"({stats['certified']} answered by certification, {stats['engine']} by the engine).")
    print(f"Control, one clause removed: {stats['control_search']} of {stats['control']} needed search "
          f"(at most {stats['control_max_nodes']} nodes).")


if __name__ == "__main__":
    main()
