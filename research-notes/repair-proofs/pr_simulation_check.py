"""Check the witness-overwrite simulation of PR steps on small unsatisfiable formulas.

    python3 pr_simulation_check.py

For small Tseitin formulas and small random 4-regular 3-XOR systems, finds clauses
C that are PR but not RUP for F, with several witnesses tau each (smallest and
largest domains). For each pair it builds the resolution derivation of Lemma S1 in
pr-simulation.md: one leaf C v -beta for each assignment beta to the variables tau
leaves unassigned, each checked as RUP for F, then resolution up the decision tree
to C, each line checked as RUP for the clauses derived so far. Also checks the
example of Podgorski's Remark 3.4(3), where overwrite detection fails as it must.
"""
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_dpr import Formula
from cycle_flip import tseitin_rows

PER_END = 4            # witnesses kept per clause from each end of the domain-size order


def formula(rows):
    F = Formula()
    for r in rows:
        F.add(tuple(r))
    return F


def xor_rows(n, rnd):
    """Random 4-regular 3-XOR on n variables (configuration model), unsatisfiable and full rank."""
    while True:
        sockets = [v for v in range(1, n + 1) for _ in range(4)]
        rnd.shuffle(sockets)
        eqs = [sockets[i:i + 3] for i in range(0, len(sockets), 3)]
        if any(len(set(e)) < 3 for e in eqs):
            continue
        rhs = [rnd.randrange(2) for _ in eqs]
        # Gaussian elimination over GF(2): rank of A and of [A | b]
        rows = [(sum(1 << (v - 1) for v in e), b) for e, b in zip(eqs, rhs)]
        basis, rank, consistent = {}, 0, True
        for mask, b in rows:
            while mask:
                top = mask.bit_length() - 1
                if top not in basis:
                    basis[top] = (mask, b)
                    rank += 1
                    break
                m2, b2 = basis[top]
                mask, b = mask ^ m2, b ^ b2
            else:
                if b:
                    consistent = False
        if rank < n or consistent:
            continue
        clauses = []
        for e, b in zip(eqs, rhs):
            for bits in itertools.product((0, 1), repeat=3):
                if sum(bits) % 2 != b:
                    clauses.append(tuple(v if bit == 0 else -v for v, bit in zip(e, bits)))
        return clauses


def witnesses(F, clause, nvars):
    found = []
    for om in itertools.product((0, 1, None), repeat=nvars):
        wit = [(v + 1) * (1 if b else -1) for v, b in enumerate(om) if b is not None]
        if any(x in wit for x in clause) and F.pr(clause, wit):
            found.append(wit)
    found.sort(key=len)
    return found[:PER_END] + found[-PER_END:] if len(found) > 2 * PER_END else found


def simulate(rows, clause, wit, nvars):
    """Lemma S1: derive C by resolution, one RUP leaf per assignment to the unassigned variables."""
    G = formula(rows)
    U = [v for v in range(1, nvars + 1) if v not in {abs(x) for x in wit}]
    lines = 0
    level = []
    for bits in itertools.product((0, 1), repeat=len(U)):
        leaf = tuple(clause) + tuple(-u if b else u for u, b in zip(U, bits))
        if not G.rup(leaf):
            return None
        G.add(leaf)
        lines += 1
        level.append(leaf)
    for _ in U:                                     # resolve on the last variable of each pair
        nxt = []
        for a, b in zip(level[::2], level[1::2]):
            r = a[:-1]
            if not G.rup(r):
                return None
            G.add(r)
            lines += 1
            nxt.append(r)
        level = nxt
    assert [tuple(clause)] == level
    return len(U), lines


def run(name, rows, nvars, widths):
    F = formula(rows)
    pairs = ok = 0
    worst = 0
    stats = []
    for w in widths:
        for vs in itertools.combinations(range(1, nvars + 1), w):
            for signs in itertools.product((1, -1), repeat=w):
                clause = [v * s for v, s in zip(vs, signs)]
                if F.rup(clause):
                    continue
                for wit in witnesses(F, clause, nvars):
                    res = simulate(rows, clause, wit, nvars)
                    pairs += 1
                    if res is not None:
                        ok += 1
                        worst = max(worst, res[1])
                        disc = sum(abs(x) not in vs for x in wit)
                        stats.append((disc, res[0]))
    if pairs:
        d = sorted(s[0] for s in stats)
        u = sorted(s[1] for s in stats)
        print(f"{name}: {pairs} (clause, witness) pairs, simulation verified for {ok}; "
              f"discrepancy {d[0]}-{d[-1]}, unassigned {u[0]}-{u[-1]}, most lines {worst}", flush=True)
    else:
        print(f"{name}: no PR clause that is not RUP at widths {widths}", flush=True)


def remark_3_4():
    """Podgorski's example: tau is a model of W = F, so overwrite detection fails, as it must."""
    rows = [(-4, -3, 1), (-2, 3), (4,)]
    F = formula(rows)
    C, tau = [-4, 1, 3], [1, -2, -3, 4]
    t = {abs(x): x > 0 for x in tau}
    model = all(any(t[abs(y)] == (y > 0) for y in d) for d in rows)
    print(f"Remark 3.4(3): C PR for F: {F.pr(C, tau)}; tau satisfies W = F: {model} "
          "(so overwrite detection fails, consistent with C not being implied by F)")


if __name__ == "__main__":
    remark_3_4()
    run("Tseitin K4", tseitin_rows([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], [1, 0, 0, 0]), 6, (2, 3))
    run("Tseitin prism", tseitin_rows([(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 3), (1, 4), (2, 5)],
                                      [1, 0, 0, 0, 0, 0]), 9, (2,))
    run("Tseitin K3,3", tseitin_rows([(0, 3), (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (2, 3), (2, 4), (2, 5)],
                                     [1, 0, 0, 0, 0, 0]), 9, (3,))
    rnd = random.Random(2026)
    for i in range(3):
        run(f"4-regular 3-XOR n=6 #{i}", xor_rows(6, rnd), 6, (1, 2, 3))
    for i in range(2):
        run(f"4-regular 3-XOR n=9 #{i}", xor_rows(9, rnd), 9, (1, 2))
