"""Replay Unified-SCC, Native-SCC and Native-SCC with optional rewriting."""
import argparse
import csv
import io
import json
import subprocess
import sys
from itertools import combinations, product
from pathlib import Path

import independent
import wider
from families import build_case, rename

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from solvers.scc.unified_scc import UnifiedSCC
from solvers.scc.native_scc import NativeSCC


def check_proof(rows, proof):
    """Check each implication directly against its numbered input clause."""
    if "empty_clause" in proof:
        number = proof["empty_clause"]
        assert 1 <= number <= len(rows) and not rows[number - 1]
        return
    x = proof["variable"]
    assert x > 0
    for start, path in [(x, proof["to_negative"]), (-x, proof["to_positive"])]:
        cur = start
        for number in path:
            assert 1 <= number <= len(rows)
            clause = rows[number - 1]
            assert 1 <= len(clause) <= 2 and -cur in clause
            cur = clause[-1] if clause[0] == -cur else clause[0]
        assert cur == -start


def check_answer(result, n, rows, sat):
    assert result["status"] == ("SAT" if sat else "UNSAT")
    stats = result.get("work", result)
    for key in ("nodes", "splits", "probes", "proof_checks", "max_depth"):
        assert stats[key] == 0, (key, stats[key])
    info = result["two_sat"]
    assert info["edges"] <= 2 * len(rows)
    assert info["components"] <= info["vertices"] <= 2 * n
    if sat:
        key = result["key"]
        assert type(key) is str and len(key) == n and set(key) <= set("01")
        assert all(any((key[abs(x) - 1] == "1") == (x > 0) for x in row) for row in rows)
    else:
        assert result["key"] is None
        check_proof(rows, info["certificate"])


class Checked:
    """Verify both API paths while the independent suite checks truth tables."""

    def __init__(self, engine):
        self.engine = engine

    def solve(self, n, rows):
        result = self.engine.solve(n, rows)
        assert self.engine.decide_2sat(n, rows) == result["status"]
        check_answer(result, n, rows, result["status"] == "SAT")
        return result


def replay(solvers):
    # Labels refer to the three prior CSVs. Only the SCC variants run here.
    records = []
    for label, solver in solvers.items():
        with (HERE / (label + ".csv")).open(newline="") as stream:
            for old in csv.DictReader(stream):
                assert old["engine"] == label
                w, k, c, seed = (int(old[x]) for x in ("block", "k", "connected", "seed"))
                n, rows = build_case(w, k, bool(c))
                rows = rename(n, rows, seed)
                assert n == int(old["n"]) and len(rows) == int(old["m"])
                assert old["status"] == "UNSAT"
                ans = solver.solve(n, rows)
                check_answer(ans, n, rows, False)
                stats = ans.get("work", ans)
                proof = ans["two_sat"]["certificate"]
                records.append(dict(
                    engine=label, block=w, k=k, connected=c, seed=seed,
                    n=n, m=len(rows), before=int(old["nodes"]), after=stats["nodes"],
                    splits=stats["splits"], probes=stats["probes"], status=ans["status"],
                    variable=proof["variable"], to_negative=" ".join(map(str, proof["to_negative"])),
                    to_positive=" ".join(map(str, proof["to_positive"]))))
    assert len(records) == 408 and sum(x["before"] for x in records) == 2691127
    assert sum(x["after"] for x in records) == 0
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    assert output.getvalue() == (HERE / "before-after.csv").read_text(), "Replay changed"
    print("408 counterexample and control runs. All UNSAT proofs checked. "
          "Main calls fell from 2,691,127 to zero.", flush=True)


def exhaustive(solvers):
    # Every subset of 6 unit clauses and 12 binary clauses on distinct variables.
    pool = [(x,) for x in (1, -1, 2, -2, 3, -3)]
    for a, b in combinations([1, 2, 3], 2):
        pool.extend(product((a, -a), (b, -b)))
    # Precompute sets of false clauses over all eight assignments.
    failures = []
    for word in product((0, 1), repeat=3):
        failures.append(sum(1 << i for i, row in enumerate(pool)
                            if not any(word[abs(x) - 1] == int(x > 0) for x in row)))
    totals = [0, 0]
    for mask in range(1 << len(pool)):
        rows = [row for j, row in enumerate(pool) if (1 << j) & mask]
        sat = any(not (mask & wrong) for wrong in failures)
        totals[int(sat)] += 1
        for solver in solvers.values():
            check_answer(solver.solve(3, rows), 3, rows, sat)
    assert totals == [235779, 26365]
    print("Each configuration passed 262,144 subsets, including 26,365 SAT and "
          "235,779 UNSAT. All models and proofs checked.", flush=True)


def cli_checks(backend):
    for order in ("native_scc, unified_scc", "unified_scc, native_scc"):
        code = (f"from solvers.scc import {order}\n"
                "assert native_scc.NativeSCC().decide_2sat(1, [(1,)]) == 'SAT'\n"
                "assert unified_scc.UnifiedSCC().decide_2sat(0, [()]) == 'UNSAT'")
        subprocess.run([sys.executable, "-BS", "-c", code], cwd=ROOT, check=True)

    for module in ("unified_scc", "native_scc"):
        cmd = [sys.executable, "-BS", HERE.parent / (module + ".py"), "--backend", backend]
        for file, status in (("forced.cnf", "SAT"), ("connected-w7-k16.cnf", "UNSAT")):
            path = HERE.parent / "examples" / file
            answer = subprocess.check_output([*cmd, path, "--decision-only"], text=True)
            assert answer.strip() == f"s {status}ISFIABLE"
            result = json.loads(subprocess.check_output([*cmd, path, "--json"], text=True))
            if status == "SAT":
                check_answer(result, 3, [(1,), (-1, 2), (-2, -3)], True)
            else:
                n, rows = build_case(7, 16, True)
                check_answer(result, n, rows, False)
        for file, method, status in [("chain16-strict.cnf", "direct", "UNSAT"),
                                     ("implication.cnf", "implication", "SAT")]:
            path = HERE.parent / "examples" / file
            result = json.loads(subprocess.check_output([*cmd, path, "--json"], text=True))
            assert result["coverage"]["method"] == method and result["status"] == status
            decision = subprocess.check_output([*cmd, path, "--decision-only", "--json"], text=True)
            assert json.loads(decision) == {"status": status}
        path = HERE.parent / "examples" / "uncertified.cnf"
        run = subprocess.run([*cmd, path, "--decision-only"], text=True, capture_output=True)
        assert run.returncode and not run.stdout and "certif" in run.stderr.lower()
    print("Both import orders and both CLIs passed.", flush=True)


def boundaries(solvers):
    class OneShot:
        def __init__(self):
            self.it = iter([(1,), (-1,)])

        def __len__(self):
            return 2

        def __iter__(self):
            return self.it

    for label, solver in solvers.items():
        for n, rows in [(-1, []), (True, []), (1, [(False,)]), (1, [(0,)]), (0, [(1,)]),
                        (3, [(), (4,)]), (1, [(1,), (-1,), (0,)]), (1, [(1.0,)]), (1, OneShot())]:
            for fn in (solver.solve, solver.decide_2sat, solver.decide_certified):
                try:
                    fn(n, rows)
                except ValueError:
                    continue
                raise AssertionError((label, n, rows, "bad input accepted"))
        # A declared label far larger than any feasible dense assignment.
        high = 10**100
        assert solver.decide_2sat(high, [(high,), (-high, 1)]) == "SAT"
        assert solver.decide_2sat(high, [(high,), (-high, 1), (-1,)]) == "UNSAT"
        assert solver.decide_certified(high, [(high, 1, 2), (high, 1, -2)]) == "SAT"
        assert solver.decide_certified(high, [(high, 1, 2), (high,)]) == "SAT"
        assert solver.decide_certified(high, [(high, 1, 2), (high,), (-high,)]) == "UNSAT"
        rows = [(high,), (-high,)]
        check_answer(solver.solve(high, rows), high, rows, False)
        for n, rows, sat in [
                (10001, [(1, 10001), (-1,)], True),
                (2, [(1, 2)] * 100001, True),
                (2, [(1, 2)] * 100001 + [(-2,), (-1,)], False)]:
            check_answer(solver.solve(n, rows), n, rows, sat)
        for n, rows, sat in [(3, [(1, 2, 3), (-1,), (-2,)], True),
                             (3, [(1, 2, 3), (-1,), (-2,), (-3,)], False)]:
            a = solver.solve(n, rows)
            assert "coverage" not in a and "two_sat" not in a
            assert a["status"] == ("SAT" if sat else "UNSAT")
            try:
                solver.decide_2sat(n, rows)
            except ValueError:
                continue
            raise AssertionError("Wider input accepted by decide_2sat")

        # A certified input bypasses the original limits. An uncertified one
        # still needs to fit the corresponding original engine.
        limit = 128 if label == "Unified" else 256
        x = limit + 1
        pair = [(1, 2, x), (1, 2, -x)]
        for n, rows in [(x, pair + [(-1,)]), (3, [(1, 2, 3)] * 100000 + [(1, 2, -3)])]:
            a = solver.solve(n, rows)
            assert a["coverage"]["method"] == "direct" and a["status"] == "SAT"
            assert len(a["key"]) == n and "1" in a["key"][:2]
            if n == x:
                assert a["key"][:2] == "01"
        # Even a contradictory prefix cannot bypass full input validation.
        prefix = [(1, 2, 3), (1, 2, -3), (-1,), (-2,)]
        invalid = [(4, prefix + [row]) for row in
                   [(0,), (False,), (5,), (1, -1), (1, 2, 2), (1, 2, 3, 4), None]]
        invalid += [(x, [(1, 2, x)]), (3, [(1, 2, 3)] * 100001)]
        for n, rows in invalid:
            try:
                solver.solve(n, rows)
            except ValueError:
                continue
            raise AssertionError((label, n, len(rows), "invalid wider input accepted"))
    print("Sparse declarations, size boundaries, invalid literals and wider fallback passed.",
          flush=True)


def main():
    if not __debug__:
        raise SystemExit("Keep Python assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--quick", action="store_true", help="Skip the 262,144-subset loop")
    cli.add_argument("--backend", choices=("auto", "python", "cpp"), default="auto")
    args = cli.parse_args()
    solvers = {"Unified": UnifiedSCC(backend=args.backend),
               "Native": NativeSCC(backend=args.backend),
               "Rewrite": NativeSCC(rewrite=True, backend=args.backend)}
    cli_checks(args.backend)
    replay(solvers)
    counts = independent.check({name: Checked(s) for name, s in solvers.items()})
    assert all(totals == {"SAT": 261, "UNSAT": 271} for totals in counts.values())
    print("Each configuration passed 532 independent cases, including 261 SAT and "
          "271 UNSAT.", flush=True)
    boundaries(solvers)
    wider.check(solvers)
    if not args.quick:
        exhaustive(solvers)
    print("All checks passed.", flush=True)


if __name__ == "__main__":
    main()
