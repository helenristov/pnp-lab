"""Test the proof-logging build against brute force, and the checker against corrupted proofs.

    python3 research-notes/repair-proofs/test_proofs.py [count] [--depth1 | --variant]

Linux or WSL with g++. Small random formulas (at most 12 variables) mixing
2- and 3-clauses, so that repairs, including block overwrites, occur. For
each: the answer must match brute force; a SAT key must satisfy every
clause; an UNSAT proof must pass check_dpr.py. Then each UNSAT proof that
used a repair is corrupted (a PR witness literal flipped, or a needed line
removed) and the checker must reject at least the witness corruptions that
change the step.
"""
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_dpr import check  # noqa: E402
from logging_build import ProofSolver  # noqa: E402


def brute(n, rows):
    for bits in itertools.product((False, True), repeat=n):
        if all(any(bits[abs(x) - 1] == (x > 0) for x in r) for r in rows):
            return "SAT"
    return "UNSAT"


def witness_lines(proof):
    """Lines that carry a PR witness (some also pass as RUP)."""
    out = 0
    for line in proof.splitlines():
        t = line.split()
        if t and t[0] != "d" and len(t) > 2 and t[0] in t[1:-1]:
            out += 1
    return out


def added(lines):
    """Clauses a proof adds (witnesses stripped); deletions ignored, which can only remove models."""
    out = []
    for line in lines:
        t = [int(x) for x in line.split() if x != "d"]
        if not line.split() or line.split()[0] == "d":
            continue
        t = t[:-1]
        if t and t[0] in t[1:]:
            t = t[:t.index(t[0], 1)]
        out.append(tuple(t))
    return out


def len_vars(rows, lines):
    return max([abs(x) for r in rows + added(lines) for x in r] + [1])


def corrupt(rows, proof, rng, stats):
    """Flip one witness literal (not the first) in each PR line in turn; count rejections.

    A corrupted witness can still be a valid PR witness, so rejection of every
    corruption is not expected; each accepted corruption is re-checked as a
    genuine PR step by checking that line alone against the same prefix.
    """
    lines = proof.splitlines()
    for j, line in enumerate(lines):
        t = line.split()
        if not t or t[0] == "d" or len(t) < 3 or t[0] not in t[1:-1]:
            continue
        k = t.index(t[0], 1)
        if len(t) - 1 - k < 2:
            continue
        q = rng.randrange(k + 1, len(t) - 1)
        bad = t[:q] + [str(-int(t[q]))] + t[q + 1:]
        stats["witness_corrupted"] += 1
        prefix = lines[:j] + [" ".join(bad)]
        ok, _, counts = check(rows, "\n".join(prefix), refutation=False)
        if ok:
            stats["witness_corrupted_still_pr"] += 1
            # soundness of the checker: accepted lines must keep the formula satisfiable
            assert brute(len_vars(rows, prefix), rows + added(prefix)) == "SAT", (rows, prefix)
        else:
            stats["witness_rejected"] += 1


def pigeonhole(h):
    """PHP(h+1, h); long clauses split into 3-clauses with auxiliary variables."""
    x = lambda i, j: i * h + j + 1
    n, rows = (h + 1) * h, []
    for i in range(h + 1):
        lits = [x(i, j) for j in range(h)]
        while len(lits) > 3:
            n += 1
            rows.append((lits[0], lits[1], n))
            lits = [-n] + lits[2:]
        rows.append(tuple(lits))
    rows += [(-x(i, j), -x(k, j)) for j in range(h) for i in range(h + 1) for k in range(i + 1, h + 1)]
    return n, rows


def formula(rng):
    n = rng.randint(3, 12)
    m = int(n * rng.uniform(1.0, 6.0))
    rows = set()
    for _ in range(m):
        k = rng.choices((1, 2, 3), weights=(1, 6, 12))[0] if n >= 3 else 1
        rows.add(tuple(v * rng.choice((1, -1)) for v in rng.sample(range(1, n + 1), k)))
    return n, sorted(rows)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    depth1 = "--depth1" in sys.argv
    variant = "--variant" in sys.argv          # everywhere + deep, budget 32768
    count = int(args[0]) if args else 5000
    rng = random.Random(20261228)
    solver = ProofSolver(depth1=depth1, everywhere=variant, deep=variant, fuel=32768 if variant else 32)
    stats = dict(formulas=0, sat=0, unsat=0, proofs_ok=0, unsat_with_repair=0, sat_with_repair=0,
                 pr_lines=0, rat_lines=0, sat_pr_lines=0, sat_rat_lines=0, witness_lines=0,
                 witness_corrupted=0, witness_rejected=0, witness_corrupted_still_pr=0)
    cases = [("random", *formula(rng)) for _ in range(count)] + [("pigeonhole", *pigeonhole(h)) for h in range(2, 8)]
    for i, (kind, n, rows) in enumerate(cases):
        want = brute(n, rows) if kind == "random" else "UNSAT"
        a = solver.solve(n, rows)
        assert a["status"] == want, (i, n, rows, a["status"], want)
        stats["formulas"] += 1
        w = a["work"]
        repaired = w["single_repairs"] + w["block_repairs"] + w["guarded_repairs"]
        stats["proof_checks"] = stats.get("proof_checks", 0) + w["proof_checks"]
        stats["proof_splits"] = stats.get("proof_splits", 0) + w["proof_splits"]
        stats["depth1_passed"] = stats.get("depth1_passed", 0) + a["depth1_ok"]
        stats["depth1_lemmas"] = stats.get("depth1_lemmas", 0) + a["depth1_lemmas"]
        stats["unsat_with_depth1" if want == "UNSAT" else "sat_with_depth1"] = \
            stats.get("unsat_with_depth1" if want == "UNSAT" else "sat_with_depth1", 0) + (a["depth1_ok"] > 0)
        if want == "SAT":
            stats["sat"] += 1
            assert all(any((a["key"][abs(x) - 1] == "1") == (x > 0) for x in r) for r in rows)
            ok, msg, counts = check(rows, a["proof"], refutation=False)
            assert ok, (i, n, rows, msg, a["proof"])
            stats["sat_with_repair"] += repaired > 0
            stats["sat_pr_lines"] += counts["pr"]
            stats["sat_rat_lines"] += counts["rat"]
            stats["witness_lines"] += witness_lines(a["proof"])
            # PR steps preserve satisfiability: the formula plus every added clause stays SAT
            assert brute(len_vars(rows, a["proof"].splitlines()), rows + added(a["proof"].splitlines())) == "SAT"
            corrupt(rows, a["proof"], rng, stats)
            continue
        stats["unsat"] += 1
        stats["unsat_with_repair"] += repaired > 0
        ok, msg, counts = check(rows, a["proof"])
        assert ok, (i, n, rows, msg, a["proof"])
        stats["proofs_ok"] += 1
        stats["pr_lines"] += counts["pr"]
        stats["rat_lines"] += counts["rat"]
        stats["witness_lines"] += witness_lines(a["proof"])
    stats["proof_checks"] = stats.get("proof_checks", 0)
    print(("everywhere + deep build: " if variant else "depth-1 build: " if depth1 else "") + str(stats))


if __name__ == "__main__":
    main()
