"""Verify both certificate backends against the Python implementation.

Build the optional extension first, then run
python3 -BS solvers/scc/tests/verify_backend.py
An uncertified input returns None. No general search or timing is performed.
"""
import random
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from reprlib import repr as short


def same(a, b):
    """Compare the whole result, including evidence ordering and scalar types."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def outcome(checker, n, rows, decision):
    try:
        return checker(n, rows, decision_only=decision)
    except ValueError as exc:
        return type(exc), exc.args


def randomized():
    rng = random.Random(20261220)
    for i in range(3000):
        n = rng.choice((3, 4, 5, 7, 12, 63, 64, 65, 127, 128, 129, 256, 257))
        labels = rng.sample(range(1, n + 1), min(n, rng.randrange(3, 13)))
        rows = []
        for _ in range(rng.randrange(1, 21)):
            width = rng.choice((1, 2, 3, 3, 3) if i % 3 else (3,))
            row = [v * rng.choice((-1, 1)) for v in rng.sample(labels, width)]
            rows.append(row)
            if width == 3 and rng.randrange(3):
                other = row.copy()
                other[rng.randrange(3)] *= -1
                rng.shuffle(other)
                rows.append(other)
            if rng.randrange(6) == 0:
                rows.append(row[::-1])
        if i % 37 == 0:
            rows.append([])
        rng.shuffle(rows)
        rows = [tuple(r) if rng.randrange(2) else r for r in rows]
        yield n, tuple(rows) if i % 2 else rows, None


def edges():
    yield 0, [], True
    yield 0, [()], False
    yield 3, [(1, 1), (-1, 1), (2, -2)], True
    yield 7, [(7,), (-7,), (1, 2, 3)], False
    yield 4, [(2, 1, 4), (2, 1, -4), (-3, 1, 2), (3, 2, 1),
              (2, 1, 4), (1, 2)], True
    yield 5, [[-5, 1, 3], [-3, 1, -5], [1, 5, 2], [-2, 5, 1], [-1]], False
    yield 5, [(), (1, 3, -5), (), (3, 1, 5)], False
    yield 3, [(1, 2, 3)] * 1001, None
    yield 5, [(1, 2), (3, 4, 5)], None
    yield 7, [(2, 1, 7), (1, 2, -7), (3, -2, 7), (3, -7, -2),
              (3, 1, 4), (-6, 3, 1), (3, 5, 1)], True
    for n in (15, 16, 17, 4096):
        yield n, [(-n, 1), (-1, 2), (-2, 3), (n,)], True
        yield n, [(n, 1, 2), (n, 1, -2), (-1,), (-n,)], False
        yield n, [(1, 2, n), (-n, 2, 1)], True


def invalid():
    for n in (-1, True, 3.0, None):
        yield n, []
    for rows in (None, "123", [1], [set()], [(0,)], [(4,)], [(True,)],
                 [(1, 2, 3, 4)], [(1, 2, 1)], [(1, -1, 2)],
                 [(1, 1), (1, 2, 3)], [(1, 2, 3), (-1, 1)],
                 [(1, 2, 3), None], [(1, 2, 3), (0,)],
                 [(), (1, 2, 3), (4,)], [(1, 2, 3), (True,)],
                 [(1, 2, 3), (2.0,)], [(1, 2, 3), (1 << 100,)]):
        yield 3, rows


def boundaries():
    # The paired triples give a chain on all 256 variables (512 vertices).
    chain = [(i, -(i + 1), z) for i in range(1, 256)
             for z in ((i + 1) % 256 + 1, -((i + 1) % 256 + 1))]
    yield "full graph SAT", 256, chain, True, False
    yield "full graph UNSAT", 256, chain + [(-1,), (256,)], False, False
    yield "variable limit", 256, [(1, 2, 256), (1, 2, -256)], True, False
    yield "above variable limit", 257, [(1, 2, 257), (1, 2, -257)], True, True
    limit = [(1, 2, 4), (1, 2, -4)] * 50000
    yield "clause limit", 4, limit, True, False
    yield "above clause limit", 4, limit + [(3,)], True, True


def main():
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled")
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from solvers.scc import _certfast
    from solvers.scc._backend import Checker
    from solvers.scc._binary_coverage import solve_certified as stock
    from solvers.scc.tests.compare_runtime import panels

    backends = {name: Checker(name).solve_certified for name in ("python", "cpp")}
    totals = Counter()
    dispatch = Counter()

    def compare(n, rows, decision, tag, *, delegate=None):
        before = deepcopy(rows)
        expected = outcome(stock, n, rows, decision)
        for name, checker in backends.items():
            got = outcome(checker, n, rows, decision)
            assert same(rows, before), ("input changed", name, tag)
            assert same(got, expected), (name, tag, short(expected), short(got))
        # An implementation that always delegates could pass both comparisons.
        # Check the extension directly to distinguish delegation from rejection.
        raw = _certfast.certify(n, rows, decision)
        assert same(rows, before), ("extension changed input", tag)
        if delegate is not None:
            assert (raw is NotImplemented) == delegate, ("dispatch", tag)
        if raw is not NotImplemented:
            assert same(raw, expected), ("extension", tag, short(expected), short(raw))
        return expected, raw

    def check(label, cases, modes=(False, True), *, malformed=False, panel=False):
        count = 0
        for count, (n, rows, sat) in enumerate(cases, 1):
            if malformed or n > 256:
                delegate = True
            else:
                delegate = all(len(row) < 3 for row in rows)
            for decision in modes:
                tag = label, count, decision, n, short(rows)
                expected, raw = compare(n, rows, decision, tag, delegate=delegate)
                if malformed:
                    assert expected[0] is ValueError, tag
                    route = "invalid"
                elif expected is None:
                    route = "uncertified"
                else:
                    if sat is not None:
                        assert expected["status"] == ("SAT" if sat else "UNSAT"), tag
                    route = expected["status"]
                totals[route] += 1
                if panel and not decision:
                    if raw is NotImplemented:
                        dispatch["reference"] += 1
                    elif raw is None:
                        dispatch["rejected"] += 1
                    else:
                        dispatch[raw["coverage"]["method"]] += 1
        print(f"{label}  {count:,} inputs x {len(modes)} modes", flush=True)
        return count

    check("edge", edges())
    check("invalid", ((n, rows, None) for n, rows in invalid()), malformed=True)
    # Never request a full assignment for a huge sparse declaration.
    for n in (2**31, 2**63, 2**100):
        check(f"sparse-{n.bit_length()}", [
            (n, [(n, 1, 2), (n, -2, 1)], True),
            (n, [(-n, 1, 2), (1, 2, n), (-1,), (-2,)], False),
            (n, [(n, 1, 2)], None),
        ], modes=(True,))
    check("randomized", randomized())
    groups = panels()
    assert len(groups) == 10
    count = sum(check(name, cases, panel=True) for name, cases in groups.items())
    assert count == 12212, count
    assert dispatch == {"reference": 8, "direct": 4354, "implication": 6904,
                        "rejected": 946}, dispatch
    assert totals == {"SAT": 20477, "UNSAT": 6137, "uncertified": 3863,
                      "invalid": 44}, totals
    print("Panel dispatch in full mode", dict(dispatch))
    print(f"Matched {sum(totals.values()):,} results per backend", dict(totals))

    for label, n, rows, sat, delegate in boundaries():
        for decision in (False, True):
            answer, _ = compare(n, rows, decision, (label, decision), delegate=delegate)
            assert answer["status"] == ("SAT" if sat else "UNSAT"), label
            if label.startswith("full graph"):
                assert answer["two_sat"]["vertices"] == 512, label
        print(label, "Python" if delegate else "compiled", answer["status"], flush=True)
    print("Six additional boundary inputs matched in both modes.")


if __name__ == "__main__":
    main()
