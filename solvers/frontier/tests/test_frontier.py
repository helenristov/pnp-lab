"""Brute-force correctness checks for the frontier pipeline.

    python solvers/frontier/tests/test_frontier.py [count]

For small formulas from every family, compare the pipeline's verdict with an
exhaustive truth table, and pass every SAT or UNSAT answer through check.py.
Also confirm that check.py rejects corrupted answers.
"""
from itertools import product
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import solve                     # noqa: E402
from recognizers import METHODS                # noqa: E402
from check import check                        # noqa: E402
import families as fam                         # noqa: E402


def brute(n, rows):
    for bits in product((False, True), repeat=n):
        if all(any(bits[abs(x) - 1] == (x > 0) for x in r) for r in rows):
            return "SAT"
    return "UNSAT"


def cases(count):
    rng = random.Random(20261227)
    for i in range(count):
        n = rng.randint(3, 12)
        kind = i % 7
        if kind == 0:
            yield "random", fam.random_3sat(n, rng.uniform(0.5, 7), i)
        elif kind == 1:
            yield "horn", fam.hidden_horn(n, rng.uniform(1, 6), i, units=rng.uniform(0.05, 0.4))
        elif kind == 2:
            yield "xor", fam.xor_3sat(n, rng.uniform(0.3, 1.4), i)
        elif kind == 3:
            yield "banded", fam.banded_3sat(n, rng.uniform(2, 7), min(n, 5), i)
        elif kind == 4:
            k = rng.randint(1, 3)
            yield "mixed", fam.mixture([fam.random_3sat(4, rng.uniform(1, 8), i * 10 + j)
                                        for j in range(k)], i)
        elif kind == 5:
            rows = [tuple(rng.choice((1, -1)) * v for v in rng.sample(range(1, n + 1), rng.randint(1, min(n, 4))))
                    for _ in range(rng.randint(1, 4 * n))]
            yield "wide", (n, rows)
        else:
            rows = [tuple(rng.choice((1, -1)) * v for v in rng.sample(range(1, n + 1), 2))
                    for _ in range(rng.randint(1, 3 * n))]
            yield "2cnf", (n, rows)


def configurations():
    yield dict()
    yield dict(probing=False)
    yield dict(probing=False, autarky=False)
    yield dict(decompose=False)
    for name in METHODS:                        # each recognizer on its own
        yield dict(probing=False, autarky=False, order=(name,))


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 700
    checked = unknown = 0
    for label, (n, rows) in cases(count):
        truth = brute(n, rows)
        for config in configurations():
            answer = solve(n, rows, **config)
            if answer["status"] == "UNKNOWN":
                unknown += 1
                continue
            assert answer["status"] == truth, (label, config, n, rows, answer)
            check(n, rows, answer)
            checked += 1
    print(f"{checked} answers matched brute force and passed check.py; {unknown} declined")

    # The checker must reject corrupted answers.
    n, rows = fam.xor_3sat(9, 1.3, 5)
    rejected = 0
    for seed in range(40):
        n, rows = fam.random_3sat(8, 6.5, 1000 + seed)
        answer = solve(n, rows)
        if answer["status"] == "SAT":
            bad = dict(answer, key=answer["key"][:-1] + ("0" if answer["key"][-1] == "1" else "1"))
            if brute(n, [r for r in rows]) and not all(
                    any((bad["key"][abs(x) - 1] == "1") == (x > 0) for x in r) for r in rows):
                try:
                    check(n, rows, bad)
                except AssertionError:
                    rejected += 1
        elif answer["status"] == "UNSAT":
            for bad_proof in (answer["proof"][:-1], [[1]] + answer["proof"], [[]]):
                try:
                    check(n, rows, dict(answer, proof=bad_proof, xor=None))
                except AssertionError:
                    rejected += 1
    # Fabricated UNSAT claim for a satisfiable formula.
    try:
        check(3, [(1, 2, 3)], dict(status="UNSAT", proof=[[]]))
    except AssertionError:
        rejected += 1
    else:
        raise AssertionError("checker accepted a false UNSAT proof")
    print(f"check.py rejected {rejected} corrupted answers")


if __name__ == "__main__":
    main()
