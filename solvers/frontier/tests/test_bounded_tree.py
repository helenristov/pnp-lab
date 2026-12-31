"""Brute-force checks for the shortest-clause rule of backdoor_tree.

    python solvers/frontier/tests/test_bounded_tree.py [count]

For small formulas from every test family, and for larger random 3-SAT and
pigeonhole formulas, each tree is built with the full Frontier pipeline and
with a propagation-only pipeline, which makes the tree plain DPLL:
  * the verdict matches an exhaustive truth table (pigeonhole is known UNSAT),
    and every SAT or UNSAT answer passes the unchanged check.py;
  * the tree never has more leaves than its stats["bound_leaves"];
  * worst_case_leaves gives the tribonacci numbers for width 3, growing by
    the factor 1.8393 per variable.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import families as fam                         # noqa: E402
from backdoor import backdoor_tree, worst_case_leaves  # noqa: E402
from check import check                        # noqa: E402
from test_frontier import brute, cases         # noqa: E402

PROPAGATION_ONLY = dict(probing=False, autarky=False, order=())


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    assert [worst_case_leaves(m) for m in range(10)] == [1, 1, 2, 4, 7, 13, 24, 44, 81, 149]
    assert [worst_case_leaves(m, 2) for m in range(8)] == [1, 1, 2, 3, 5, 8, 13, 21]
    assert worst_case_leaves(5, 1) == 1
    assert abs(worst_case_leaves(301) / worst_case_leaves(300) - 1.839286755214161) < 1e-12

    formulas = [(label, f, None) for label, f in cases(count)]
    formulas += [("random 3-SAT", fam.random_3sat(n, r, 9_000_000 + 1000 * n + s), None)
                 for n in (13, 14, 15) for r in (3.5, 4.26, 5.0) for s in range(2)]
    formulas += [(f"pigeonhole {k + 1}->{k}", fam.pigeonhole(k), "UNSAT") for k in (2, 3, 4)]

    trees = branched = tight = 0
    largest = (0, None)
    for label, (n, rows), known in formulas:
        truth = known or brute(n, rows)
        for options in ({}, PROPAGATION_ONLY):
            for complete in (False, True):
                answer = backdoor_tree(n, rows, rule="shortest", max_leaves=None,
                                       complete=complete, **options)
                assert answer["status"] == truth, (label, n, rows, options, answer)
                check(n, rows, answer)
                s = answer["stats"]
                assert s["leaves"] <= s["bound_leaves"], (label, n, rows, options, s)
                trees += 1
                if s["leaves"] > 1:
                    branched += 1
                    tight += s["leaves"] == s["bound_leaves"]
                if s["leaves"] > largest[0]:
                    largest = (s["leaves"], f"{label}, {s['bound_variables']} variables, "
                                            f"bound {s['bound_leaves']}")
    print(f"{trees} shortest-rule trees matched the truth table and passed check.py")
    print(f"{branched} of them branched; none exceeded its worst-case leaf bound, "
          f"and {tight} met it exactly")
    print(f"largest tree: {largest[0]} leaves ({largest[1]})")


if __name__ == "__main__":
    main()
