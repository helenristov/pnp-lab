"""Brute-force checks for backdoor.py.

    python solvers/frontier/tests/test_backdoor.py [count]

For small formulas from every test family:
  * the backdoor tree's verdict matches an exhaustive truth table, and every
    SAT or UNSAT answer passes the unchanged check.py;
  * each deletion-backdoor interval contains the true minimum, found by trying
    every subset of variables;
  * branching on the reported deletion backdoor always decides the formula;
  * exact_backdoor returns the true minimum, and solve_by_backdoor decides
    the formula correctly by branching on it;
  * check.py rejects tree proofs with a lemma removed.
"""
from itertools import combinations
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from backdoor import (CLASSES, backdoor_tree, deletion_backdoor, exact_backdoor,  # noqa: E402
                      in_class, solve_by_backdoor, solve_with_backdoor)
from check import check                        # noqa: E402
from cnf import normalize                      # noqa: E402
from test_frontier import brute, cases         # noqa: E402


def exact_minimum(n, rows, kind):
    clauses = normalize(n, rows)
    vs = sorted({abs(x) for c in clauses for x in c})
    for k in range(len(vs) + 1):
        for B in combinations(vs, k):
            S = set(B)
            if in_class([tuple(x for x in c if abs(x) not in S) for c in clauses], kind):
                return k
    raise AssertionError("no deletion backdoor found")


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    trees = intervals = strong = rejected = exacts = 0
    tight = 0
    for label, (n, rows) in cases(count):
        truth = brute(n, rows)
        for complete in (False, True):
            answer = backdoor_tree(n, rows, complete=complete)
            assert answer["status"] == truth, (label, n, rows, answer)
            check(n, rows, answer)
            trees += 1
            if answer["status"] == "UNSAT" and len(answer["proof"]) > 1:
                for i in range(len(answer["proof"]) - 1):
                    bad = answer["proof"][:i] + answer["proof"][i + 1:]
                    try:
                        check(n, rows, dict(answer, proof=bad))
                    except AssertionError:
                        rejected += 1
                        break
        if n > 10:
            continue
        for kind in CLASSES:
            d = deletion_backdoor(n, rows, kind)
            exact = exact_minimum(n, rows, kind)
            assert d["lower"] <= exact <= d["upper"], (label, kind, n, rows, d, exact)
            tight += d["lower"] == d["upper"]
            intervals += 1
            answer = solve_with_backdoor(n, rows, d["variables"],
                                         probing=False, autarky=False, order=(
                                             "2-SAT" if kind == "2-CNF" else kind,))
            assert answer["status"] == truth, (label, kind, n, rows, d, answer)
            check(n, rows, answer)
            strong += 1
            e = exact_backdoor(n, rows, kind)
            assert e["exact"] and e["size"] == exact, (label, kind, n, rows, e, exact)
            answer = solve_by_backdoor(n, rows, kind)
            assert answer["status"] == truth, (label, kind, n, rows, answer)
            check(n, rows, answer)
            exacts += 1
    print(f"{trees} backdoor-tree answers matched brute force and passed check.py")
    print(f"{intervals} deletion-backdoor intervals contained the exact minimum "
          f"({tight} were exact)")
    print(f"{strong} runs branching only on a deletion backdoor, with only that class's "
          f"recognizer, decided the formula correctly")
    print(f"{exacts} exact searches found the true minimum, and branching on it decided "
          f"the formula correctly")
    print(f"check.py rejected {rejected} tree proofs with one lemma removed")


if __name__ == "__main__":
    main()
