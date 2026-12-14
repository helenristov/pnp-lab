"""Independent exact audit. No algorithm in this module is called by solver.py.

A cube (p,q) fixes true bits p and false bits q. All other bits are free.
The exact search may take exponential time. Only run it for small experiments.
"""
import csv
import json
from collections import Counter
from experiment import CONFIG, RESULTS, cases, digest

NAMES = tuple(CONFIG)


def masks(literals):
    p = q = 0
    for x in literals:
        if x > 0:
            p |= 1 << (x - 1)
        else:
            q |= 1 << (-x - 1)
    assert not (p & q)
    return p, q


def all_cubes(clauses, p=0, q=0):
    """Split on a frequent variable, or take a unit. No failed-literal test."""
    while clauses:
        c = min(clauses, key=len)
        if not c:
            return
        if len(c) > 1:
            freq = Counter(abs(x) for clause in clauses for x in clause)
            i = max(freq, key=freq.get)
            yield from all_cubes([(i,)] + clauses, p, q)
            yield from all_cubes([(-i,)] + clauses, p, q)
            return
        x = c[0]
        if x > 0:
            p |= 1 << (x - 1)
        else:
            q |= 1 << (-x - 1)
        clauses = [tuple(v for v in row if v != -x) if -x in row else row
                   for row in clauses if x not in row]
    assert not p & q
    yield p, q


def count(n, cubes):
    return sum(1 << (n - (p | q).bit_count()) for p, q in cubes)


def check(n, rules, original, result):
    """Verify all reported effects against all models, including partial runs."""
    cubes = original
    repairs = wide = both = changes = 0
    assigned = set()
    for step in result["trace"]:
        kind, lits, seed = step["action"], step["values"], step["seed"]
        assert len({abs(v) for v in lits}) == len(lits)
        assert all(1 <= abs(v) <= n and abs(v) not in assigned for v in lits)
        assigned.update(map(abs, lits))
        a, b = masks(lits)
        if kind == "conflict":
            assert not cubes and not lits and result["status"] == "UNSAT"
            continue
        assert lits
        retained = [(p | a, q | b) for p, q in cubes if not (p & b or q & a)]
        if kind in ("forced", "refuted"):
            assert count(n, retained) == count(n, cubes)
            assert kind != "refuted" or lits == [-seed]
        elif kind == "complete":
            assert seed in lits and retained and result["status"] == "SAT"
        elif kind == "repair":
            repairs += 1
            wide = max(wide, len(lits))
            assert seed in lits
            s, t = masks([seed])
            # A nonempty retained side is mandatory whenever a valid key exists.
            assert bool(retained) == bool(cubes)
            opposite = False
            for p, q in cubes:
                if not (p & t or q & s):
                    # Every old model that agrees with the seed must contain W.
                    assert (p | s) & a == a and (q | t) & b == b
                if p & s or q & t:
                    continue
                opposite = True
                # Overwrite the whole block. Unspecified bits outside it stay free.
                newp, newq = (p & ~b) | a, (q & ~a) | b
                assert all(newp & cp or newq & cq for cp, cq in rules)
                # Free bits can be set against W. This is the exact largest
                # Hamming change to an existing solution in this cube.
                changes = max(changes, (a & ~p).bit_count() + (b & ~q).bit_count())
            both += int(opposite and bool(retained))
        else:
            raise AssertionError(kind)
        cubes = retained
    status = result["status"]
    if status == "SAT":
        key = result["key"]
        assert len(key) == n and set(key) <= {"0", "1"}
        p = int(key[::-1], 2) if n else 0
        assert all((p & a) or (~p & b) for a, b in rules)
        assert any(not (p & q0 or ~p & p0) for p0, q0 in cubes)
    elif status == "UNSAT":
        assert not original and result["key"] is None
        assert result["trace"][-1]["action"] == "conflict"
    else:
        assert status == "UNKNOWN" and result["key"] is None
    return {"repairs": repairs, "max_width": wide, "two_sided": both, "max_change": changes}


def audit():
    totals = Counter()
    with (RESULTS / "runs.jsonl").open() as full, \
         (RESULTS / "audit.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["group", "n", "id", "sha256", "solutions", "mode", "status",
                         "up_calls", "repairs", "max_width", "two_sided", "max_change"])
        for i, (group, seed, n, ident, f) in enumerate(cases(), 1):
            row = json.loads(next(full))
            signature = digest(f)
            assert (row["group"], row["seed"], row["n"], row["id"],
                    row["sha256"]) == (group, seed, n, ident, signature)
            rules = [masks(c) for c in f]
            cubes = list(all_cubes(f))
            assert all(all(p & a or q & b for a, b in rules) for p, q in cubes)
            num = count(n, cubes)
            for name in NAMES:
                r = row[name]
                v = check(n, rules, cubes, r)
                if name.startswith("cap"):
                    assert v["max_width"] <= int(name[3:])
                if name.startswith("control"):
                    assert not v["repairs"]
                totals[group, name, r["status"]] += 1
                writer.writerow([group, n, ident, signature, num, name, r["status"],
                                 r["stats"]["up"], *v.values()])
            if i % 20 == 0:
                out.flush()
                print(f"Audited {i} inputs", flush=True)
        assert i == 320 and not full.read()
    for name, value in sorted(totals.items()):
        print(*name, value)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so audit assertions are enabled.")
    audit()
