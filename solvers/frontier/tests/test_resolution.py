"""Every Frontier refutation without an XOR certificate is a resolution refutation.

    python solvers/frontier/tests/test_resolution.py [count]

For small formulas from every test family, and for random 3-SAT and pigeonhole
formulas, each UNSAT answer from pipeline.solve, solve_by_backdoor and
backdoor_tree (both rules, full and propagation-only pipelines) is converted
by resolution.py into explicit resolution steps, which the independent
check_resolution verifies. The conversion never uses more than n steps per
lemma, so it never derives more than n * L clauses from L lemmas. This is the
first half of the lower bound in BACKDOORS.md. XOR and spectral certificates
occur only at the root of a tree, and to_resolution rejects them.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import families as fam                          # noqa: E402
from backdoor import backdoor_tree, solve_by_backdoor  # noqa: E402
from check import check                         # noqa: E402
from pipeline import solve                      # noqa: E402
from resolution import check_resolution, to_resolution  # noqa: E402
from test_frontier import brute, cases          # noqa: E402

PROPAGATION_ONLY = dict(probing=False, autarky=False, order=())


def rejected(f, *args):
    try:
        f(*args)
    except (AssertionError, ValueError):
        return True
    return False


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    formulas = [(label, f, None) for label, f in cases(count)]
    formulas += [("random 3-SAT", fam.random_3sat(n, r, 9_100_000 + 1000 * n + s), None)
                 for n in (13, 14, 15) for r in (4.26, 5.0) for s in range(3)]
    formulas += [("random 3-SAT", fam.random_3sat(n, 5.0, 9_200_000 + 1000 * n + s), "?")
                 for n in (40, 50, 60) for s in range(3)]
    formulas += [(f"pigeonhole {k + 1}->{k}", fam.pigeonhole(k), "UNSAT") for k in (2, 3, 4, 5)]

    converted = global_ = 0
    worst = (0.0, None)
    for label, (n, rows), known in formulas:
        truth = known if known in ("SAT", "UNSAT") else (None if known else brute(n, rows))
        answers = [("pipeline", solve(n, rows))]
        answers += [(f"deletion backdoor into {kind}", solve_by_backdoor(n, rows, kind))
                    for kind in ("2-CNF", "Horn")] if n <= 20 else []
        for options, name in (({}, "full"), (PROPAGATION_ONLY, "propagation")):
            for rule in ("frequency", "shortest"):
                answers.append((f"{rule} tree, {name} pipeline",
                                backdoor_tree(n, rows, rule=rule, max_leaves=None,
                                              complete=True, **options)))
        for how, answer in answers:
            if answer["status"] != "UNSAT":
                continue
            assert truth in (None, "UNSAT"), (label, how, n, rows)
            check(n, rows, answer)
            if answer.get("xor") or answer.get("spectral") or answer.get("projection"):
                global_ += 1
                if "tree" in how:
                    assert answer["stats"]["leaves"] == 1, (label, how)
                assert rejected(to_resolution, n, rows, answer["proof"])
                continue
            lines, stats = to_resolution(n, rows, answer["proof"])
            derived = check_resolution(n, rows, lines)
            lemmas = len(answer["proof"])
            assert stats["max_steps"] <= n, (label, how)
            assert derived <= n * lemmas, (label, how, derived, n, lemmas)
            converted += 1
            share = derived / (n * lemmas)
            if share > worst[0]:
                worst = (share, f"{label}, {how}, {n} variables, {lemmas} lemmas, {derived} steps")

    # The checker rejects a wrong resolvent and a wrong input; the converter rejects a non-RUP lemma.
    n, rows = fam.pigeonhole(3)
    lines, _ = to_resolution(n, rows, backdoor_tree(n, rows, complete=True, **PROPAGATION_ONLY)["proof"])
    k = next(i for i, line in enumerate(lines) if line[1] is not None and line[0])
    clause, i, j = lines[k]
    extra = next(v for v in range(1, n + 1) if v not in clause and -v not in clause)
    assert rejected(check_resolution, n, rows, lines[:k] + [(clause | {extra}, i, j)] + lines[k + 1:])
    assert rejected(check_resolution, n, rows, [(frozenset({1}), None, None)] + lines)
    assert rejected(to_resolution, n, rows, [(1,), ()])

    print(f"{converted} refutations became explicit resolution refutations that check_resolution accepted")
    print(f"{global_} XOR, projection or spectral certificates, all at a tree's root or from the pipeline itself, were rejected as expected")
    print(f"largest share of the n * L allowance used: {worst[0]:.3f} ({worst[1]})")


if __name__ == "__main__":
    main()
