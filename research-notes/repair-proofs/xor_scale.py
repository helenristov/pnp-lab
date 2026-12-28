"""Proof size and repair discrepancy on random 3-XOR, Gaussian elimination off.

    python3 research-notes/repair-proofs/xor_scale.py [--sizes 12,16,...] [--count 10]
                                                      [--density 2] [--workers 6] [--timeout 300]

Random 3-XOR: m = round(density * n) equations x_a + x_b + x_c = b (mod 2)
on distinct random triples with random right-hand sides, each written as
its 4 clauses. Only unsatisfiable systems are kept (checked by Gaussian
elimination here, in Python; the logging build has elimination off).
Resolution needs 2^Omega(n) on these for constant density above the
threshold (Ben-Sasson & Wigderson), and the Podgorski preprint (Zenodo,
8 Dec 2026, not peer reviewed) claims the same for SPR without new
variables, leaving PR with large discrepancy open.

Two logging builds: "default" (root repairs only, as released) and
"unlimited" (repairs at every node, depth-3 checks, 4 guard readings,
unlimited budget). Every repair line is measured as in discrepancy.py and
every finished proof is checked by dpr-trim.
Writes xor-scale.csv and xor-scale-summary.md.
"""
import argparse
import collections
import csv
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import discrepancy as D  # noqa: E402
import discrepancy_scale as S  # noqa: E402  (registers the "unlimited" build and its work())

BUILD_NAMES = {"default": "default (root repairs)", "unlimited": "everywhere + deep, unlimited"}


def inconsistent(n, eqs):
    """Gaussian elimination over GF(2): True if the system has no solution."""
    pivots = {}
    for vars_, b in eqs:
        row = 0
        for v in vars_:
            row ^= 1 << v
        row |= b << (n + 1)
        while row & ((1 << (n + 1)) - 1):
            top = (row & ((1 << (n + 1)) - 1)).bit_length() - 1
            if top in pivots:
                row ^= pivots[top]
            else:
                pivots[top] = row
                break
        else:
            if row:
                return True
    return False


def random_xor(n, density, seed):
    rnd = random.Random(seed)
    m = round(density * n)
    for attempt in range(1000):
        triples = set()
        while len(triples) < m:
            triples.add(tuple(sorted(rnd.sample(range(1, n + 1), 3))))
        eqs = [(t, rnd.randrange(2)) for t in sorted(triples)]
        if inconsistent(n, eqs):
            rows = []
            for (a, b, c), rhs in eqs:
                for x in range(8):
                    bits = [(x >> k) & 1 for k in range(3)]
                    if sum(bits) % 2 != rhs:
                        rows.append(tuple(v if bit == 0 else -v for v, bit in zip((a, b, c), bits)))
            return rows, m, attempt
    raise RuntimeError("no unsatisfiable system found")


def work(job):
    r = S.work(job)
    r["build"] = job[4]
    print(f"done {r['case']} {r['build']}: {r['status']}, {r['nodes']} nodes, {r['proof_lines']} lines, "
          f"{r['repair_lines']} repairs, {r['dbig']} need > 3, dpr-trim {r['dpr_trim']}", flush=True)
    return r


def tseitin(N, seed):
    """Odd-charge Tseitin formula on a random connected simple cubic graph with N vertices
    (configuration model with rejection). Variables are edges; one vertex has charge 1."""
    rnd = random.Random(seed)
    while True:
        points = [v for v in range(N) for _ in range(3)]
        rnd.shuffle(points)
        edges = [tuple(sorted(points[k:k + 2])) for k in range(0, len(points), 2)]
        if any(a == b for a, b in edges) or len(set(edges)) < len(edges):
            continue
        adj = {v: [] for v in range(N)}
        for e, (a, b) in enumerate(edges, 1):
            adj[a].append(e)
            adj[b].append(e)
        seen, stack = {0}, [0]
        while stack:
            v = stack.pop()
            for e in adj[v]:
                a, b = edges[e - 1]
                for w in (a, b):
                    if w not in seen:
                        seen.add(w)
                        stack.append(w)
        if len(seen) < N:
            continue
        eqs = [(tuple(adj[v]), 1 if v == 0 else 0) for v in range(N)]
        rows = []
        for (a, b, c), rhs in eqs:
            for x in range(8):
                bits = [(x >> k) & 1 for k in range(3)]
                if sum(bits) % 2 != rhs:
                    rows.append(tuple(v if bit == 0 else -v for v, bit in zip((a, b, c), bits)))
        return len(edges), rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="12,16,20,24,28,32,36,40")
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--density", type=float, default=2.0)
    ap.add_argument("--builds", default="default,unlimited")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--tag", default="")
    ap.add_argument("--family", default="random", choices=["random", "tseitin"],
                    help="tseitin: sizes are vertex counts of a random cubic graph")
    args = ap.parse_args()
    builds = args.builds.split(",")
    D.BUILDS.setdefault("default", dict())
    jobs = []
    for n in [int(x) for x in args.sizes.split(",")]:
        for i in range(args.count):
            if args.family == "tseitin":
                nv, rows = tseitin(n, 93000 + 100 * n + i)
            else:
                rows, m, _ = random_xor(n, args.density, 91000 + 100 * n + i)
                nv = n
            for b in builds:
                jobs.append((f"n={nv}", f"x{n}-{i}", nv, rows, b))
    from logging_build import ProofSolver
    for b in builds:
        ProofSolver(**D.BUILDS[b])                 # build once before forking
    D.work = work
    results, timeouts = D.run(jobs, args.workers, args.timeout)
    name = "xor-scale" + (("-" + args.tag) if args.tag else "")
    fields = ["case", "build", "n", "status", "nodes", "solve_s", "proof_lines", "repair_lines", "invalid",
              "rup", "d0", "d1", "d2", "d3", "dbig", "max_written", "max_min", "inexact", "dpr_trim"]
    with open(HERE / f"{name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(results, key=lambda r: (r["build"], r["n"], r["case"])))
    head = ("Tseitin formulas on random cubic graphs (odd charge); n counts edge variables, "
            "2n/3 vertices, 4 clauses per vertex" if args.family == "tseitin" else
            f"Density {args.density} equations per variable (4 clauses each)")
    text = [f"# {'Tseitin' if args.family == 'tseitin' else 'Random 3-XOR'} with Gaussian elimination off", "",
            f"{head}, {args.count} unsatisfiable systems per size, "
            f"timeout {args.timeout:.0f} s. Generated by xor_scale.py.", ""]
    for b in builds:
        text += [f"## {BUILD_NAMES.get(b, b)}", "",
                 "| n | Clauses | Refuted | Timeouts | Median nodes | Median proof lines | Repair lines | Smallest witness: 0 extras | 1–3 | > 3 | Max smallest witness | Verified by dpr-trim |",
                 "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for n in sorted({j[2] for j in jobs}):
            rs = [r for r in results if r["build"] == b and r["n"] == n]
            to = sum(1 for t in timeouts if t[4] == b and t[2] == n)
            tot = sum(r["repair_lines"] for r in rs)
            zero = sum(r["rup"] + r["d0"] for r in rs)
            un = [r for r in rs if r["status"] == "UNSAT"]
            med = lambda k: statistics.median([r[k] for r in rs]) if rs else "–"
            text.append(f"| {n} | {len(next(j[3] for j in jobs if j[2] == n))} | {len(un)} | {to} | {med('nodes')} | {med('proof_lines')} | {tot} | "
                        f"{(f'{100 * zero / tot:.1f}%') if tot else '–'} | {sum(r['d1'] + r['d2'] + r['d3'] for r in rs)} | "
                        f"{sum(r['dbig'] for r in rs)} | {max((r['max_min'] for r in rs), default='–')} | "
                        f"{sum(r['dpr_trim'] == 'VERIFIED' for r in un)} of {len(un)} |")
        text.append("")
    text.append(f"Invalid repair lines: {sum(r['invalid'] for r in results)}. "
                f"Lines whose minimum is an upper bound: {sum(r['inexact'] for r in results)}.")
    (HERE / f"{name}-summary.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main()
