"""Small-discrepancy PR certificates for first moves on Paper 04's family.

Paper 04 (research-papers/04) samples a strict 3-CNF F on n variables:
for each i, 8 rows (x_i | -x_j | -x_k) and 8 rows (-x_i | x_j | -x_k) with
fresh random partners, plus 20n rows on random triples with an odd number
of positive literals. All-ones satisfies every row and, with high
probability after deleting a few rows on short cycles, is the only model.
Paper 04 proves that every valid first substitution of 1..n/8 variables
needs 2^Omega(n) resolution lines, and notes that PR with a full-model
witness makes the check vacuous.

Question here: can the first move x_i := 1 (adding the unit clause (x_i))
be certified by ONE PR step whose witness sets few variables besides x_i?
That is, the minimum discrepancy of a PR witness for (x_i) in F.

The minimum is computed exactly (up to a cap). alpha = {x_i = 0}. For a
witness w with w(x_i) = 1, a clause c touched by w and not satisfied by w
must have its rest (c minus the variables of w) RUP from F & alpha. If that
fails for w, it fails for every extension w' of w unless w' satisfies c:
the rest only shrinks, and RUP is monotone under weakening. So every valid
witness extending w sets some literal of that rest true, and a branching
search over those literals (at most 2 per clause) is complete. Iterative
deepening gives the exact minimum.

Also runs the default proof-logging build on F & -x_i (unsatisfiable when
all-ones is the only model) and records the logged DPR proof of x_i.

Short-cycle deletion is not done; uniqueness is checked directly instead.
Paper 04's bounds are asymptotic (its delta is 2^-56), so nothing here
tests them at these sizes; the experiment measures the trend.

    python3 paper04_pr.py [--sizes 20,30,...] [--seeds 3] [--cap 24]
Writes paper04-pr.csv and paper04-pr-summary.md.
"""
import argparse
import csv
import random
import statistics
import sys
import time
from pathlib import Path

from check_dpr import Formula, check

HERE = Path(__file__).resolve().parent


def generate(n, seed):
    rnd = random.Random(seed)
    rows = set()
    for i in range(1, n + 1):
        others = [v for v in range(1, n + 1) if v != i]
        for _ in range(8):
            j, k = rnd.sample(others, 2)
            rows.add(tuple(sorted((i, -j, -k), key=abs)))
        for _ in range(8):
            j, k = rnd.sample(others, 2)
            rows.add(tuple(sorted((-i, j, -k), key=abs)))
    patterns = [(1, -1, -1), (-1, 1, -1), (-1, -1, 1), (1, 1, 1)]
    for _ in range(20 * n):
        t = rnd.sample(range(1, n + 1), 3)
        p = rnd.choice(patterns)
        rows.add(tuple(sorted((a * s for a, s in zip(t, p)), key=abs)))
    return sorted(rows)


class Search:
    def __init__(self, rows, target, cap, node_cap):
        self.F = Formula()
        for r in rows:
            self.F.add(r)
        self.alpha = [-target]
        self.target = target
        self.cap = cap
        self.node_cap = node_cap
        self.nodes = 0
        self.cache = {}

    def rest_ok(self, rest):
        key = tuple(sorted(rest))
        r = self.cache.get(key)
        if r is None:
            r = self.F.propagate(self.alpha + [-y for y in rest])
            self.cache[key] = r
        return r

    def failing(self, w):
        """The failing clause with the fewest repair options, as a list of literals."""
        best = None
        touched = set()
        for v, val in w.items():
            touched |= self.F.occ.get(-v if val else v, set())
        for cid in touched:
            c = self.F.clauses[cid]
            if any(w.get(abs(y)) == (y > 0) for y in c):
                continue
            rest = [y for y in c if abs(y) not in w]
            if not rest or not self.rest_ok(rest):
                if not rest:
                    return []          # cannot be repaired: dead end
                if best is None or len(rest) < len(best):
                    best = rest
                    if len(best) == 1:
                        break
        return best                    # None: w is a valid witness

    def dfs(self, w, budget):
        self.nodes += 1
        if self.nodes > self.node_cap:
            raise TimeoutError
        f = self.failing(w)
        if f is None:
            return dict(w)
        if not f or budget == 0:
            return None
        for y in f:
            w[abs(y)] = y > 0
            found = self.dfs(w, budget - 1)
            del w[abs(y)]
            if found:
                return found
        return None

    def minimum(self):
        """(discrepancy, witness) or (None, 'more than cap') / (None, 'node cap')."""
        w = {abs(self.target): self.target > 0}
        try:
            for d in range(self.cap + 1):
                found = self.dfs(w, d)
                if found:
                    return d, found
        except TimeoutError:
            return None, "node cap"
        return None, f"> {self.cap}"


def engine_proof(n, rows, target):
    from crosscheck import dpr_trim
    from logging_build import ProofSolver
    solver = engine_proof.solver = getattr(engine_proof, "solver", None) or ProofSolver()
    phi = [tuple(r) for r in rows] + [(-target,)]
    t = time.perf_counter()
    a = solver.solve(n, phi)
    out = dict(engine=a["status"], engine_nodes=a["work"]["nodes"], engine_s=round(time.perf_counter() - t, 2))
    if a["status"] == "UNSAT":
        ok, msg, counts = check(phi, a["proof"])
        out.update(proof_lines=sum(1 for l in a["proof"].splitlines() if l.split() and l.split()[0] != "d"),
                   proof_pr=counts["pr"] + counts["rat"], check_dpr="VERIFIED" if ok else "REJECTED: " + msg,
                   dpr_trim=dpr_trim(n, phi, a["proof"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="20,30,40,60,80,120,160,240")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--targets", type=int, default=8, help="variables per formula (all if 0)")
    ap.add_argument("--cap", type=int, default=24)
    ap.add_argument("--node-cap", type=int, default=200000)
    ap.add_argument("--no-engine", action="store_true")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    results = []
    for n in [int(x) for x in args.sizes.split(",")]:
        for seed in range(args.seeds):
            rows = generate(n, 1000 * n + seed)
            rnd = random.Random(seed)
            targets = list(range(1, n + 1)) if not args.targets else sorted(rnd.sample(range(1, n + 1), min(args.targets, n)))
            for t in targets:
                s = Search(rows, t, args.cap, args.node_cap)
                t0 = time.perf_counter()
                d, w = s.minimum()
                row = dict(n=n, seed=seed, m=len(rows), target=t,
                           rup=s.F.rup((t,)), min_discrepancy=d if d is not None else "",
                           note="" if d is not None else w,
                           witness_ones=(sum(1 for v, val in w.items() if val) - 1) if d is not None else "",
                           search_nodes=s.nodes, search_s=round(time.perf_counter() - t0, 2))
                if d is not None:
                    ok = s.F.pr((t,), [v if val else -v for v, val in w.items()])
                    assert ok, "witness found by search failed the PR check"
                if not args.no_engine:
                    row.update(engine_proof(n, rows, t))
                results.append(row)
                print(row, flush=True)
    keys = list(dict.fromkeys(k for r in results for k in r))
    name = "paper04-pr" + (("-" + args.tag) if args.tag else "")
    with open(HERE / f"{name}.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows(results)
    summary(results, args, HERE / f"{name}-summary.md")


def summary(results, args, path):
    md = ["# Paper 04's family: smallest PR witness for a first move x_i := 1", "",
          f"Exact search, cap {args.cap} extra variables, node cap {args.node_cap}. "
          f"{args.seeds} formulas per size, {args.targets or 'all'} targets each. Generated by paper04_pr.py.", "",
          "| n | Clauses (median) | Targets | Unique model (all F & -x_i UNSAT) | RUP | Min discrepancy: median | max | Not found within cap | Logged proof of x_i: median lines | median PR lines | Verified (both checkers) |",
          "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for n in sorted({r["n"] for r in results}):
        rs = [r for r in results if r["n"] == n]
        ds = [r["min_discrepancy"] for r in rs if r["min_discrepancy"] != ""]
        eng = [r for r in rs if "engine" in r]
        uniq = "–" if not eng else f"{sum(r['engine'] == 'UNSAT' for r in eng)} of {len(eng)}"
        unsat = [r for r in eng if r["engine"] == "UNSAT"]
        ver = sum(r["check_dpr"] == "VERIFIED" and r["dpr_trim"] == "VERIFIED" for r in unsat)
        md.append(f"| {n} | {statistics.median(r['m'] for r in rs):.0f} | {len(rs)} | {uniq} | "
                  f"{sum(bool(r['rup']) for r in rs)} | {statistics.median(ds) if ds else '–'} | {max(ds) if ds else '–'} | "
                  f"{len(rs) - len(ds)} | "
                  f"{statistics.median(r['proof_lines'] for r in unsat) if unsat else '–'} | "
                  f"{statistics.median(r['proof_pr'] for r in unsat) if unsat else '–'} | "
                  f"{ver} of {len(unsat)} |")
    path.write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
