"""Compare the adaptive tree's two branching rules on random 3-SAT at ratio 4.26.

    python solvers/frontier/backdoor_bound.py [--workers 6]

"frequency" is the default rule. "shortest" branches on a literal of a shortest
unsatisfied clause, which bounds every tree by about 1.8393^m leaves for m
relevant variables (BACKDOORS.md). Both rules run on the formulas of the
scaling study (same generator and seeds), once with the full Frontier pipeline
at each node and once with unit propagation only, where the tree is plain DPLL.
Each formula is solved in one pass: SAT stops at the first solution, and an
UNSAT tree is complete. Every SAT and UNSAT answer passes check.py.
Writes results/backdoors-bound.csv and results/backdoors-bound-summary.md.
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
from backdoor_scaling import fit                         # noqa: E402
from check import check                                  # noqa: E402

PIPELINES = {"full": {}, "propagation": dict(probing=False, autarky=False, order=())}
SIZES = {"full": (50, 75, 100, 125), "propagation": (50, 75, 100)}
RULES = ("frequency", "shortest")
SEEDS = range(20)
MAX_LEAVES = 1 << 15
MAX_SECONDS = 150
HARD_SECONDS = 240
FIELDS = ("pipeline", "rule", "n", "seed", "m", "status", "leaves", "nodes", "depth",
          "proof_lemmas", "seconds", "bound_variables", "log2_bound_leaves")


def formula(n, s):
    return fam.random_3sat(n, 4.26, 7_000_000 + 1000 * n + s)


def run(task):
    pipeline, rule, n, s = task
    _, rows = formula(n, s)
    t = perf_counter()
    answer = backdoor_tree(n, rows, rule=rule, max_leaves=MAX_LEAVES,
                           max_seconds=MAX_SECONDS, **PIPELINES[pipeline])
    if answer["status"] != "UNKNOWN":
        check(n, rows, answer)
    seconds = perf_counter() - t
    st = answer["stats"]
    bound = st.get("bound_leaves")
    return dict(pipeline=pipeline, rule=rule, n=n, seed=s, m=len(rows),
                status=answer["status"] if answer["status"] != "UNKNOWN" else "LIMIT",
                leaves=st["leaves"], nodes=st["nodes"], depth=st["depth"],
                proof_lemmas=len(answer.get("proof", [])), seconds=round(seconds, 3),
                bound_variables=st.get("bound_variables", ""),
                log2_bound_leaves=round(math.log2(bound), 2) if bound else "")


def on_limit(task):
    pipeline, rule, n, s = task
    return dict(pipeline=pipeline, rule=rule, n=n, seed=s, m=round(4.26 * n), status="LIMIT",
                leaves="", nodes="", depth="", proof_lemmas="", seconds=HARD_SECONDS,
                bound_variables="", log2_bound_leaves="")


def summarize(rows):
    med = lambda xs: statistics.median(xs) if xs else None
    f = lambda x: "-" if x is None else f"{x:,g}"
    by = defaultdict(dict)
    for r in rows:
        by[r["pipeline"], r["n"]].setdefault(r["rule"], {})[r["seed"]] = r
    lines = ["| Pipeline | Variables | Rule | SAT / UNSAT / limit | UNSAT: median leaves "
             "| SAT: median Frontier calls to first solution | Median seconds "
             "| log2 of the median leaf bound |",
             "|---|---:|---|---:|---:|---:|---:|---:|"]
    series = defaultdict(list)
    pairs = []
    for (pipeline, n), rules in sorted(by.items()):
        for rule in RULES:
            rs = list(rules[rule].values())
            u = [r for r in rs if r["status"] == "UNSAT"]
            s = [r for r in rs if r["status"] == "SAT"]
            lim = len(rs) - len(u) - len(s)
            ul = med([r["leaves"] for r in u])
            bounds = [r["log2_bound_leaves"] for r in rs if r["log2_bound_leaves"] != ""]
            lines.append(f"| {pipeline} | {n} | {rule} | {len(s)} / {len(u)} / {lim} | {f(ul)} "
                         f"| {f(med([r['nodes'] for r in s]))} | {f(med([r['seconds'] for r in rs]))} "
                         f"| {f(med(bounds))} |")
            if ul and lim == 0:
                series[pipeline, rule].append((n, ul))
        a, b = rules["frequency"], rules["shortest"]
        both = [(a[k]["leaves"], b[k]["leaves"]) for k in a
                if a[k]["status"] == b[k]["status"] == "UNSAT"]
        if both:
            ratios = [y / x for x, y in both]
            pairs.append(f"| {pipeline} | {n} | {len(both)} | {sum(y < x for x, y in both)} "
                         f"/ {sum(y == x for x, y in both)} / {sum(y > x for x, y in both)} "
                         f"| {statistics.median(ratios):.2f} |")
    lines += ["", "| Pipeline | Variables | UNSAT formulas decided by both rules "
              "| Shortest rule used fewer / equal / more leaves | Median ratio of leaves, shortest ÷ frequency |",
              "|---|---:|---:|---:|---:|"] + pairs
    lines += ["", "| UNSAT median leaves (sizes with no limit hits) | Doubles every | R² exponential |",
              "|---|---:|---:|"]
    for (pipeline, rule), pts in sorted(series.items()):
        if len(pts) >= 3:
            d, r1, _, _ = fit(pts)
            lines.append(f"| {pipeline} pipeline, {rule} rule ({pts[0][0]}–{pts[-1][0]}) "
                         f"| {d:.1f} variables | {r1:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    work = [(p, rule, n, s) for p in PIPELINES for n in SIZES[p] for s in SEEDS for rule in RULES]
    work.sort(key=lambda t: t[2])
    start = perf_counter()
    rows = schedule(work, args.workers, target=run, hard=HARD_SECONDS, on_limit=on_limit)
    out = HERE / "results"
    with open(out / "backdoors-bound.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    summary = summarize(rows)
    (out / "backdoors-bound-summary.md").write_text(
        "# Shortest-clause versus frequency branching, random 3-SAT at ratio 4.26\n\n"
        f"{len(rows)} trees in {perf_counter() - start:.0f} s. Leaf limit {MAX_LEAVES:,}, "
        f"soft time limit {MAX_SECONDS} s, hard limit {HARD_SECONDS} s.\n\n" + summary + "\n",
        encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
