"""Blocked clauses that are not RUP on Paper 04's unsatisfiable variant.

    python3 blocked_check.py

For a literal l, take every row r containing -l, pick in each a literal t_r
on another variable, and form C = (l or -t_r for every r). C is blocked on l
(each resolvent on l contains t_r and -t_r), so it is RAT, and its witness
(l true, every t_r true) assigns only C's own variables, so it is also SPR.
On a formula with no short cycles, no row has two of C's variables, so unit
propagation from the negation of C does nothing and C is not RUP. This
script builds such clauses on sampled F' = F + one all-negative row, and
checks PR (with that witness) and RUP with check_dpr.py. See
one-step-bound.md, "Why condition (N) fails at constant width".
"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_dpr import Formula
from paper04_pr import generate


def blocked_clause(rows, lit, rnd):
    occ = [r for r in rows if -lit in r]
    used = {abs(lit)}
    clause, witness = [lit], [lit]
    for r in occ:
        options = [t for t in r if abs(t) not in used]
        if not options:
            return None
        t = rnd.choice(options)
        used.add(abs(t))
        clause.append(-t)
        witness.append(t)
    return clause, witness


SAMPLES = 6


def main():
    print("Each clause is tested on F' and again on F' minus the rows, other than")
    print("the rows containing -l, that hold two of the clause's variables (the rows")
    print("Proposition 11's girth condition excludes).")
    for n in (200, 1000, 4000):
        rnd = random.Random(n)
        rows = generate(n, 0)
        a, b, c = rnd.sample(range(1, n + 1), 3)
        rows = rows + [(-a, -b, -c)]
        F = Formula()
        for r in rows:
            F.add(tuple(r))
        out = []
        for _ in range(SAMPLES):
            v = rnd.randrange(1, n + 1)
            lit = v if rnd.random() < 0.5 else -v
            bc = blocked_clause(rows, lit, rnd)
            if bc is None:
                continue
            clause, witness = bc
            vs = {abs(x) for x in clause}
            extra = [r for r in rows if -lit not in r and len(vs & {abs(x) for x in r}) >= 2]
            G = Formula()
            drop = set(extra)
            for r in rows:
                if r not in drop:
                    G.add(tuple(r))
            out.append((len(clause), F.pr(clause, witness), F.rup(clause), len(extra),
                        G.pr(clause, witness), G.rup(clause)))
        if not out:
            continue
        k = len(out)
        print(f"n={n}: {k} clauses, width median {statistics.median(o[0] for o in out)}; "
              f"on F': PR {sum(o[1] for o in out)}, RUP {sum(o[2] for o in out)}; "
              f"rows removed median {statistics.median(o[3] for o in out)} of {len(rows)}; "
              f"after removal: PR {sum(o[4] for o in out)}, RUP {sum(o[5] for o in out)}")


if __name__ == "__main__":
    main()
