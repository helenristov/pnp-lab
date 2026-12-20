"""Independent truth-table and propagation checks for the 2-CNF entry points."""

from itertools import product
from random import Random


def _satisfies(rows, key):
    return all(any((key[abs(x) - 1] == "1") == (x > 0) for x in row)
               for row in rows)


def _cases():
    core = [(1, 2), (1, -2), (-1, 3), (-1, -3)]
    yield "no variables", 0, [], True
    yield "empty clause", 0, [()], False
    yield "unused variables", 9, [], True
    yield "empty at end", 2, [(1, 2), ()], False
    yield "positive unit", 1, [(1,)], True
    yield "negative unit", 1, [(-1,)], True
    yield "opposite units", 1, [(-1,), (1,)], False
    yield "repeated positive", 1, [(1, 1)], True
    yield "repeated negative", 1, [(-1, -1)], True
    yield "repetition conflict", 1, [(1, 1), (-1, -1)], False
    yield "tautology", 2, [(-2, 2), (2, -2), (-2,)], True
    yield "duplicate clauses", 2, [(1, 2)] * 5 + [(-1,)], True
    yield "four-clause core", 3, core, False
    for i in range(4):
        yield f"drop core clause {i}", 3, core[:i] + core[i + 1:], True
    yield "disconnected core", 6, [(-4, 5), (-5, 6), (-6, 4)] + core, False

    rng = Random(20261219)
    for i in range(512):
        n = rng.randint(1, 7)
        literals = tuple(range(1, n + 1)) + tuple(range(-n, 0))
        rows = [tuple(rng.choice(literals) for _ in range(rng.choice((1, 2, 2, 2))))
                for _ in range(rng.randint(1, 4 * n))]
        sat = any(_satisfies(rows, key) for key in product("01", repeat=n))
        yield f"seeded {i}", n, rows, sat

    # A positive first variable forces every successive variable to be true.
    n = 4097
    chain = [(1,)] + [(-i, i + 1) for i in range(1, n)]
    yield "long chain", n, chain, True
    yield "long chain conflict", n, chain + [(-n,)], False


def check(solvers):
    """Check decisions, witnesses and search counters. Return outcome totals."""
    if not {"Unified", "Native"}.issubset(solvers):
        raise ValueError("Supply Unified and Native")
    counts = {name: {"SAT": 0, "UNSAT": 0} for name in solvers}
    for tag, n, rows, sat in _cases():
        expected = "SAT" if sat else "UNSAT"
        for name, solver in solvers.items():
            answer = solver.solve(n, list(rows))
            work = answer.get("work", answer)
            if answer["status"] != expected:
                raise AssertionError((name, tag, expected, answer["status"]))
            if work["nodes"] != 0 or work["splits"] != 0:
                raise AssertionError((name, tag, work["nodes"], work["splits"]))
            key = answer["key"]
            if sat:
                if (not isinstance(key, str) or len(key) != n or set(key) - set("01")
                        or not _satisfies(rows, key)):
                    raise AssertionError((name, tag, "invalid witness"))
            elif key is not None:
                raise AssertionError((name, tag, "witness for UNSAT"))
            counts[name][expected] += 1
    return counts
