"""Brute-force checks for extension.py.

    python solvers/frontier/tests/test_extension.py [count]

For small formulas from every test family and small random 3-SAT, random
flat and nested definitions are added, and:
  * the extended tree's verdict matches an exhaustive truth table of the
    input, and check_extended accepts every answer;
  * each refutation converts to an explicit resolution refutation of the
    extension, that is, an extended resolution refutation of the input;
  * definitions that use a later variable, and false refutations, are rejected;
  * search_definitions returns definitions whose tree has the reported size.
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import families as fam                           # noqa: E402
from extension import (check_extended, extend, extended_tree,  # noqa: E402
                       search_definitions)
from resolution import check_resolution, to_resolution  # noqa: E402
from test_frontier import brute, cases           # noqa: E402


def random_defs(n, rng, k, nested):
    defs = []
    for i in range(k):
        top = n + i if nested else n
        u, v = rng.sample(range(1, top + 1), 2) if top >= 2 else (1, 1)
        defs.append((u * rng.choice((1, -1)), v * rng.choice((1, -1))))
    return defs


def rejected(f, *args):
    try:
        f(*args)
    except (AssertionError, ValueError):
        return True
    return False


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20261231)
    formulas = list(cases(count))
    formulas += [("random 3-SAT", fam.random_3sat(n, r, 9_400_000 + 1000 * n + s))
                 for n in (10, 12, 14) for r in (4.26, 5.0) for s in range(3)]
    trees = refutations = defined = 0
    for label, (n, rows) in formulas:
        if n < 2:
            continue
        truth = brute(n, rows)
        for nested in (False, True):
            defs = random_defs(n, rng, rng.randrange(0, 6), nested)
            answer = extended_tree(n, rows, defs)
            assert answer["status"] == truth, (label, n, rows, defs, answer["status"])
            check_extended(n, rows, defs, answer)
            trees += 1
            defined += answer["stats"]["defined_branches"] > 0
            if truth == "UNSAT":
                N, clauses = extend(n, rows, defs)
                lines, _ = to_resolution(N, clauses, answer["proof"])
                check_resolution(N, clauses, lines)
                refutations += 1
                assert rejected(check_extended, n, rows, [(n + 1, 1)] + defs, answer)
            else:
                assert rejected(check_extended, n, rows, defs, dict(status="UNSAT", proof=[[]]))

    searched = 0
    for n in (20, 30):
        for s in range(3):
            _, rows = fam.random_3sat(n, 5.0, 9_500_000 + 1000 * n + s)
            for mode in ("flat", "nested"):
                found = search_definitions(n, rows, mode, seed=s, steps=3, proposals=4)
                again = extended_tree(n, rows, found["defs"])
                assert again["status"] == found["status"]
                assert again["stats"]["leaves"] == found["best"] <= found["base"]
                if again["status"] != "UNKNOWN":
                    check_extended(n, rows, found["defs"], again)
                searched += 1

    print(f"{trees} extended trees matched the truth table and passed check_extended")
    print(f"{defined} of them branched on a defined variable")
    print(f"{refutations} refutations became extended resolution refutations that check_resolution accepted")
    print(f"{searched} definition searches reproduced their reported tree size")


if __name__ == "__main__":
    main()
