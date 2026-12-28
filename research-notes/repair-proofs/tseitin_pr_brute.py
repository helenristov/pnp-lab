"""Brute-force search for PR witnesses of narrow clauses on small Tseitin formulas.

    python3 tseitin_pr_brute.py

For each small cubic graph (charge 1 on vertex 0), every non-tautological clause
of width at most W, and every partial assignment omega (each edge 0, 1 or
unassigned) that satisfies the clause, checks whether omega is a PR witness
(check_dpr.Formula.pr). Reports, per width, how many clauses are RUP, how many
are PR but not RUP, and the smallest witness found for those. See
tseitin-pr-narrow.md.
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_dpr import Formula
from cycle_flip import tseitin_rows

GRAPHS = {
    "K4 (girth 3)": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    "K3,3 (girth 4)": [(0, 3), (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (2, 3), (2, 4), (2, 5)],
    "prism (girth 3)": [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 3), (1, 4), (2, 5)],
}


def run(name, edges, max_width):
    N = 1 + max(max(e) for e in edges)
    rows = tseitin_rows(edges, [1 if v == 0 else 0 for v in range(N)])
    F = Formula()
    for r in rows:
        F.add(tuple(r))
    m = len(edges)
    omegas = list(itertools.product((0, 1, None), repeat=m))
    for w in range(1, max_width + 1):
        rup = pr_only = spr = total = 0
        smallest = None
        min_extra = None
        for vs in itertools.combinations(range(1, m + 1), w):
            for signs in itertools.product((1, -1), repeat=w):
                clause = [v * s for v, s in zip(vs, signs)]
                total += 1
                if F.rup(clause):
                    rup += 1
                    continue
                cv = {abs(x) for x in clause}
                for signs2 in itertools.product((1, -1), repeat=w):
                    wit = [v * s for v, s in zip(vs, signs2)]
                    if any(x in wit for x in clause) and F.pr(clause, wit):
                        spr += 1
                        break
                found = None
                for om in sorted(omegas, key=lambda o: sum(b is not None for b in o)):
                    wit = [(e + 1) * (1 if b else -1) for e, b in enumerate(om) if b is not None]
                    if not any(x in wit for x in clause):
                        continue
                    if F.pr(clause, wit):
                        found = wit
                        break
                if found is not None:
                    pr_only += 1
                    extra = sum(abs(x) not in cv for x in found)
                    min_extra = extra if min_extra is None else min(min_extra, extra)
                    if smallest is None or len(found) < len(smallest[1]):
                        smallest = (clause, found)
        print(f"{name}, width {w}: {total} clauses, RUP {rup}, PR but not RUP {pr_only}, SPR but not RUP {spr}"
              + (f", fewest extra witness variables {min_extra}" if min_extra is not None else "")
              + (f"; e.g. {smallest[0]} with witness {smallest[1]}" if smallest else ""), flush=True)


if __name__ == "__main__":
    run("K4 (girth 3)", GRAPHS["K4 (girth 3)"], 3)
    run("K3,3 (girth 4)", GRAPHS["K3,3 (girth 4)"], 3)
    run("prism (girth 3)", GRAPHS["prism (girth 3)"], 2)
