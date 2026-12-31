"""How Frontier backdoor trees grow with n on random 3-SAT at ratio 4.26.

    python solvers/frontier/backdoor_scaling.py [--workers 6]

Uses the formulas of scale.py's ratio-4.26 test (same generator and seeds), so
the results line up with Native-SCC's search nodes in results/scaling.csv.
Unsatisfiable formulas get a complete tree, whose size is the refutation's
size. Satisfiable ones are counted up to the first solution. Every answer
passes check.py. Writes results/backdoor-scaling.csv and -summary.md.
"""
import argparse
import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import families as fam                                   # noqa: E402
from backdoor import backdoor_tree                       # noqa: E402
from backdoor_measure import schedule                    # noqa: E402
from check import check                                  # noqa: E402

SIZES = (50, 75, 100, 125, 150, 175)
SEEDS = range(20)
MAX_LEAVES = 1 << 15
MAX_SECONDS = 150
HARD_SECONDS = 240


def formula(n, s):
    return fam.random_3sat(n, 4.26, 7_000_000 + 1000 * n + s)


def run(task):
    n, s = task
    _, rows = formula(n, s)
    t = perf_counter()
    answer = backdoor_tree(n, rows, max_leaves=MAX_LEAVES, max_seconds=MAX_SECONDS)
    if answer["status"] == "SAT":
        check(n, rows, answer)
        mode = "first solution"
    else:
        # Refutation: build the whole tree.
        answer = backdoor_tree(n, rows, complete=True, max_leaves=MAX_LEAVES,
                               max_seconds=MAX_SECONDS)
        if answer["status"] != "UNKNOWN":
            check(n, rows, answer)
        mode = "complete"
    st = answer["stats"]
    return dict(n=n, seed=s, m=len(rows), status=answer["status"], mode=mode,
                leaves=st["leaves"], nodes=st["nodes"], depth=st["depth"],
                proof_lemmas=len(answer.get("proof", [])),
                seconds=round(perf_counter() - t, 3))


def on_limit(task):
    n, s = task
    return dict(n=n, seed=s, m=round(4.26 * n), status="LIMIT", mode="", leaves="",
                nodes="", depth="", proof_lemmas="", seconds=HARD_SECONDS)


def fit(points):
    """Least squares of log2(y) on n and on log2(n): (doubling, R2), (exponent, R2)."""
    xs, ys = [p[0] for p in points], [math.log2(p[1]) for p in points]

    def line(x):
        mx, my = statistics.mean(x), statistics.mean(ys)
        sxx = sum((a - mx) ** 2 for a in x)
        b = sum((a - mx) * (c - my) for a, c in zip(x, ys)) / sxx
        ss = sum((c - my) ** 2 for c in ys)
        res = sum((c - (my + b * (a - mx))) ** 2 for a, c in zip(x, ys))
        return b, 1 - res / ss
    b1, r1 = line(xs)
    b2, r2 = line([math.log2(a) for a in xs])
    return 1 / b1, r1, b2, r2


def native_nodes():
    out = defaultdict(list)
    path = HERE / "results" / "scaling.csv"
    for r in csv.DictReader(open(path)):
        if r["solver"] == "Native-SCC" and r["family"] == "Random 3-SAT, ratio 4.26" and r["nodes"]:
            out[int(r["n"])].append(float(r["nodes"]))
    return {n: statistics.median(v) for n, v in out.items()}


def summarize(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["n"]].append(r)
    native = native_nodes()
    lines = ["| Variables | SAT / UNSAT / limit | UNSAT: median leaves | UNSAT: median depth "
             "| UNSAT: median proof lemmas | SAT: median Frontier calls to first solution "
             "| Native-SCC median search nodes (same formulas) | Median seconds |",
             "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    series = defaultdict(list)
    for n in sorted(by):
        rs = by[n]
        u = [r for r in rs if r["status"] == "UNSAT"]
        s = [r for r in rs if r["status"] == "SAT"]
        lim = len(rs) - len(u) - len(s)
        med = lambda xs: statistics.median(xs) if xs else None
        ul, ud, up = med([r["leaves"] for r in u]), med([r["depth"] for r in u]), med([r["proof_lemmas"] for r in u])
        sc = med([r["nodes"] for r in s])
        f = lambda x: "-" if x is None else f"{x:,g}"
        lines.append(f"| {n} | {len(s)} / {len(u)} / {lim} | {f(ul)} | {f(ud)} | {f(up)} | {f(sc)} "
                     f"| {f(native.get(n))} | {f(med([r['seconds'] for r in rs]))} |")
        if ul and lim == 0:
            series["UNSAT tree leaves"].append((n, ul))
        if sc and lim == 0:
            series["SAT Frontier calls to first solution"].append((n, sc))
        if native.get(n):
            series["Native-SCC search nodes"].append((n, native[n]))
    lines += ["", "| Series (sizes with no limit hits) | Doubles every | Polynomial exponent "
              "| R² exponential | R² polynomial |", "|---|---:|---:|---:|---:|"]
    for name, pts in series.items():
        if len(pts) >= 3:
            d, r1, k, r2 = fit(pts)
            lines.append(f"| {name} ({pts[0][0]}–{pts[-1][0]}) | {d:.1f} variables | {k:.2f} "
                         f"| {r1:.3f} | {r2:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    work = [(n, s) for n in SIZES for s in SEEDS]
    rows = schedule(work, args.workers, target=run, hard=HARD_SECONDS, on_limit=on_limit)
    out = HERE / "results"
    with open(out / "backdoor-scaling.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    table = summarize(rows)
    (out / "backdoor-scaling-summary.md").write_text(table + "\n", encoding="utf-8", newline="\n")
    print(table)


if __name__ == "__main__":
    main()
