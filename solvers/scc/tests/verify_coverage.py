"""Verify both public solve methods on original triples, never pre-converted input.

The direct fixtures and the truth-table controls reproduce the binary coverage
study. Only the fallback controls need the original C++ engines and compiler.
"""
import argparse
import csv
import hashlib
import random
import sys
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from solvers.scc.native_scc import NativeSCC
from solvers.scc.unified_scc import UnifiedSCC

# SHA-256 of the 4,303 earlier DIMACS inputs concatenated in study order.
INPUTS = "0f98302ae83ac4615adefbb5e7cb6c813526fb06f2d74c2ba2f1d1a3dda578b9"


def signed(variables):
    return product(*[(i, -i) for i in variables])


def scramble(n, rows, seed):
    if not seed:
        return rows
    rng = random.Random(361200 + seed)
    names = list(range(1, n + 1))
    rng.shuffle(names)
    mapping = [0] + [rng.choice((1, -1)) * i for i in names]
    out = []
    for row in rows:
        changed = [mapping[abs(x)] * (1 if x > 0 else -1) for x in row]
        rng.shuffle(changed)
        out.append(tuple(changed))
    rng.shuffle(out)
    return out


def direct_inputs():
    """Three finite fixture pools with decisions independent of the solvers."""
    # Each selected binary becomes two triples. Search the original 8 words.
    pool = [c for support in combinations((1, 2, 3), 2) for c in signed(support)]
    for mask in range(1, 4096):
        binary = [p for i, p in enumerate(pool) if mask & (1 << i)]
        rows = [(*p, z) for i, p in enumerate(binary, 4) for z in (i, -i)]
        sat = any(all(set(word).intersection(c) for c in binary) for word in signed((1, 2, 3)))
        yield 3 + len(binary), rows, sat

    # Overlapping equality blocks. For the inconsistent control, forbid
    # every word of the first triple. Otherwise a constant assignment works.
    for k in (1, 2, 3, 5, 8, 15, 30, 42, 63):
        n = 2 * k + 1
        base = [c for i in range(1, n, 2) for c in signed((i, i+1, i+2)) if min(c) < 0 < max(c)]
        for bad in (False, True):
            rows = list(dict.fromkeys(base + list(signed((1, 2, 3))))) if bad else base
            for seed in range(4):
                yield n, scramble(n, rows, seed), not bad

    # Two groups of four clauses require opposite (or matching) values of
    # variable 1. The other groups can independently take constant values.
    for k in range(1, 17):
        n = 5 + 4*k
        for connected in ((False, True) if k <= 12 else (True,)):
            for seed in range(3 if k <= 10 else 1):
                for sat in (False, True):
                    rows = [(1, *tail) for tail in signed((2, 4))]
                    rows += [(1 if sat else -1, *tail) for tail in signed((3, 5))]
                    for i in range(6, n, 4):
                        for support in combinations(range(i, i+4), 3):
                            rows.extend(c for c in signed(support) if min(c) < 0 < max(c))
                        if connected:
                            rows.append((-i, i+1, i+4 if i+4 <= n else 2))
                    yield n, scramble(n, rows, seed), sat


def check_sources(rows, info):
    """Validate every derivation, independently of clause and literal order."""
    original = list(map(frozenset, rows))
    clauses = list(map(frozenset, info["clauses"]))
    assert len(clauses) == len(set(clauses)) == len(info["sources"])
    assert all(len(a) == len(b) for a, b in zip(clauses, info["clauses"]))
    for clause, parents in zip(clauses, info["sources"]):
        assert all(1 <= number <= len(rows) for number in parents)
        if len(parents) == 1:
            assert clause == original[parents[0] - 1] and len(clause) <= 2
        else:
            i, j = parents
            a, b = original[i-1], original[j-1]
            assert len(a) == len(b) == 3 and len(clause) == 2 and a & b == clause
            x, = a - b
            assert b - a == {-x}

    # Also check completeness. Try flipping every literal of every
    # original triple, independently of how production groups supports.
    pool = set(original)
    expected = {c for c in pool if len(c) < 3}
    for c in pool:
        if len(c) == 3:
            expected.update(c - {x} for x in c if (c - {x}) | {-x} in pool)
    assert expected == set(clauses)
    triples = [c for c in original if len(c) == 3]
    direct = sum(any(c - {x} in expected for x in c) for c in triples)
    assert info["direct"] == direct and info["uncovered"] == len(triples) - direct


def check_result(n, rows, answer, sat, method):
    assert answer["status"] == ("SAT" if sat else "UNSAT")
    if sat:
        key = answer["key"]
        assert len(key) == n and set(key) <= set("01")
        assert all(any((key[abs(x)-1] == "1") == (x > 0) for x in c) for c in rows)
    else:
        assert answer["key"] is None
    if method is None:
        assert "coverage" not in answer and "two_sat" not in answer
        return

    work = answer.get("work", answer)
    assert all(work[name] == 0 for name in ("nodes", "splits", "probes", "max_depth"))
    info = answer["coverage"]
    assert info["method"] == method
    check_sources(rows, info)
    assert (method == "direct") == (info["uncovered"] == 0)
    assert info["checks"] == (info["uncovered"] if sat else 0)
    if sat:
        return
    # Every edge must come from a verified candidate row. In particular,
    # evidence must use original variable IDs even after index compaction.
    proof = answer["two_sat"]["certificate"]
    candidate = info["clauses"]
    if "empty_clause" in proof:
        i = proof["empty_clause"]
        assert 1 <= i <= len(candidate) and len(candidate[i-1]) == 0
        return
    v = proof["variable"]
    assert 1 <= v <= n
    for start, leg in ((v, "to_negative"), (-v, "to_positive")):
        cur = start
        for number in proof[leg]:
            assert 1 <= number <= len(candidate)
            row = candidate[number-1]
            assert len(row) in (1, 2) and -cur in row
            cur = row[-1] if row[0] == -cur else row[0]
        assert cur == -start


def direct_checks(solvers):
    digest = hashlib.sha256()
    total = Counter()
    for n, rows, sat in direct_inputs():
        digest.update(f"p cnf {n} {len(rows)}\n".encode())
        for row in rows:
            digest.update((" ".join(map(str, row)) + " 0\n").encode())
        total[sat] += 1
        for engine in solvers:
            result = engine.solve(n, rows)
            check_result(n, rows, result, sat, "direct")
            assert engine.decide_certified(n, rows) == result["status"]
            if n == 69:
                assert len(rows) == 408 and len(result["coverage"]["clauses"]) == 200
    assert digest.hexdigest() == INPUTS
    assert total == {True: 2500, False: 1803}
    print("Per solver: 4,303 direct inputs passed (2,500 SAT, 1,803 UNSAT).", flush=True)


def census(n, limit, solvers, certified_only, *, on_selected=None):
    """Independent finite tables for 3- and 4-variable fixtures only."""
    assert (n, limit) in ((3, 8), (4, 6))
    labels = range(1, n + 1)
    words = list(map(set, signed(labels)))
    universe = (1 << len(words)) - 1

    def truth(c):
        return sum(1 << i for i, w in enumerate(words) if w.intersection(c))

    # Catalogue every truth table realizable by a subset of units and
    # binaries on these labels. No unrestricted formula recognition here.
    catalogue = {universe}
    for width in (1, 2):
        for support in combinations(labels, width):
            for c in signed(support):
                mask = truth(c)
                catalogue |= {a & mask for a in catalogue}
    assert len(catalogue) == {3: 166, 4: 4170}[n]
    pool = [c for support in combinations(labels, 3) for c in signed(support)]
    masks = list(map(truth, pool))
    # For these fixed pools, tabulate the implied pair for each distinct
    # pair of triples on one support that disagree in exactly one sign.
    mates = [[] for _ in pool]
    for j, c in enumerate(pool):
        for i in range(j):
            if set(map(abs, c)) == set(map(abs, pool[i])):
                pair = frozenset(c).intersection(pool[i])
                if len(pair) == 2:
                    covered = sum(1 << t for t, row in enumerate(pool) if pair.issubset(row))
                    mates[j].append((1 << i, truth(pair), covered))

    tested = Counter()
    queries = Counter()
    for k in range(limit + 1):
        counts = [0, 0, 0, 0]
        for subset in combinations(range(len(pool)), k):
            original = candidate = universe
            seen = covered = 0
            for j in subset:
                original &= masks[j]
                for mate, pair, coverage in mates[j]:
                    if mate & seen:
                        candidate &= pair
                        covered |= coverage
                seen |= 1 << j
            assert original & candidate == original
            if seen & ~covered == 0:
                assert original == candidate
                column = 0
            elif original == candidate:
                column = 1
            elif original in catalogue:
                column = 2
            else:
                column = 3
            counts[column] += 1
            # Reproduce the original control selection in combination order.
            if n == 4 and (column == 1 or (column >= 2 and counts[column] <= 64)):
                rows = [pool[t] for t in subset]
                method = "implication" if column == 1 else None
                if on_selected is not None:
                    on_selected(n, rows, bool(original), method)
                tested[column] += 1
                for engine in solvers:
                    if method is None:
                        try:
                            engine.decide_certified(n, rows)
                        except ValueError:
                            pass
                        else:
                            raise AssertionError("Uncertified formula received a decision")
                        if certified_only:
                            continue
                    result = engine.solve(n, rows)
                    check_result(n, rows, result, bool(original), method)
                    if method:
                        queries[engine] += result["coverage"]["checks"]
                        assert engine.decide_certified(n, rows) == result["status"]
        assert sum(counts) == comb(len(pool), k)
        yield [n, k, sum(counts), *counts]
    if n == 4:
        assert tested == {1: 6624, 2: 256, 3: 352}
        print("Per solver: 6,624 implication inputs passed.")
        print("Per solver: 608 uncertified inputs rejected by decide_certified().")
        if not certified_only:
            print("Per solver: all 608 controls reached the original engine and matched truth tables.")
        assert len(set(queries.values())) == 1
        print(f"Implication checks for these 6,624 solve() calls per solver: {queries[solvers[0]]:,}.")


def mixed_checks(solvers):
    cases = [
        (6, [(2, 3), (-3, 4), (2, 4, 6)], True, "implication"),
        (6, [(6, -2), (5, 6, -2), (-2, 6, 5)], True, "direct"),
        (7, [(6,), (6, -2, 7)], True, "implication"),
        (7, [(1, 3, 6), (7,), (-7,)], False, "implication"),
        (7, [(1, 3, 6), ()], False, "implication"),
        (9, [(2, -4, 9), (-4, 2, -9), (-2,), (4,)], False, "direct"),
    ]
    for solver in solvers:
        for n, rows, sat, method in cases:
            check_result(n, rows, solver.solve(n, rows), sat, method)
            assert solver.decide_certified(n, rows) == ("SAT" if sat else "UNSAT")
    print(f"Per solver: {len(cases)} additional mixed inputs passed.")


def main():
    if not __debug__:
        raise SystemExit("Run without -O or -OO")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--certified-only", action="store_true",
                     help="Check rejections but skip compiled fallback runs")
    cli.add_argument("--backend", choices=("auto", "python", "cpp"), default="auto")
    args = cli.parse_args()
    solvers = [UnifiedSCC(backend=args.backend), NativeSCC(backend=args.backend)]
    direct_checks(solvers)
    mixed_checks(solvers)
    assert all(s._original is None for s in solvers), "Unexpected original engine load"
    with (HERE / "coverage/census.csv").open(newline="") as stream:
        reference = [list(map(int, row)) for row in list(csv.reader(stream))[1:]]
    actual = [*census(3, 8, solvers, args.certified_only),
              *census(4, 6, solvers, args.certified_only)]
    assert actual == reference
    assert all((s._original is None) == args.certified_only for s in solvers)
    print("Both census tables matched, including the empty conjunction.")
    print("All certified results used zero main calls, splits and probes.")
    print("SAT models, all candidate sources and UNSAT paths or empty clauses checked.")


if __name__ == "__main__":
    main()
