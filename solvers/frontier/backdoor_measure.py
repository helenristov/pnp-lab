"""Measure backdoor sizes on the Frontier benchmark. See BACKDOORS.md.

    python solvers/frontier/backdoor_measure.py [--per-family 20] [--workers 6]

Takes up to --per-family evenly spaced formulas from each benchmark family,
computes deletion-backdoor intervals into 2-CNF, Horn and dual Horn, and grows
a complete Frontier backdoor tree within the leaf and time limits. Every SAT
and UNSAT tree answer passes check.py before it is counted.
Each formula runs in its own process; trees still running after HARD_SECONDS
are stopped and recorded as LIMIT.
Writes results/backdoors.csv and results/backdoors-summary.md.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
import multiprocessing as mp
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from backdoor import CLASSES, backdoor_tree, deletion_backdoor  # noqa: E402
from check import check                                        # noqa: E402
from measure import tasks                                      # noqa: E402

MAX_LEAVES = 4096
MAX_SECONDS = 30
HARD_SECONDS = 60       # a single pipeline call can outlast MAX_SECONDS; kill then


def sample(per_family):
    groups = defaultdict(list)
    for t in tasks(False):
        groups[(t[0], t[1])].append(t)
    out = []
    for key, ts in groups.items():
        if len(ts) <= per_family:
            out += ts
        else:
            step = len(ts) / per_family
            out += [ts[int(i * step)] for i in range(per_family)]
    return out


def intervals(task):
    group, family, name, n, clauses = task
    row = dict(group=group, family=family, name=name, n=n, m=len(clauses))
    for kind in CLASSES:
        d = deletion_backdoor(n, clauses, kind)
        tag = kind.replace(" ", "_").replace("-", "").lower()
        row[f"{tag}_lower"], row[f"{tag}_upper"] = d["lower"], d["upper"]
    return row


def run(task):
    n, clauses = task[3], task[4]
    row = intervals(task)
    t = perf_counter()
    answer = backdoor_tree(n, clauses, complete=True, max_leaves=MAX_LEAVES,
                           max_seconds=MAX_SECONDS)
    row["tree_seconds"] = round(perf_counter() - t, 3)
    decided = answer["status"] != "UNKNOWN" and answer.get("complete", True)
    if answer["status"] != "UNKNOWN":
        check(n, clauses, answer)
    s = answer["stats"]
    row.update(status=answer["status"], tree_complete=decided, leaves=s["leaves"],
               depth=s["depth"], nodes=s["nodes"],
               frontier_alone=s["leaves"] == 1 and s["depth"] == 0 and decided,
               leaf_methods="; ".join(f"{k} {v}" for k, v in sorted(s["leaf_methods"].items())))
    # For satisfiable formulas, also count the leaves up to the first solution.
    row["first_solution_leaves"] = ""
    if answer["status"] == "SAT":
        first = backdoor_tree(n, clauses, max_leaves=MAX_LEAVES, max_seconds=MAX_SECONDS)
        if first["status"] == "SAT":
            check(n, clauses, first)
            row["first_solution_leaves"] = first["stats"]["leaves"]
    return row


def med(xs):
    return statistics.median(xs) if xs else None


def fmt(x):
    return "-" if x is None else (f"{x:g}" if isinstance(x, (int, float)) else str(x))


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["group"], r["family"])].append(r)
    lines = ["| Family | Formulas | Median n | SAT / UNSAT / undecided | Frontier alone "
             "| UNSAT: median leaves (depth) | SAT: median leaves to first solution "
             "| SAT: complete trees within limits, median leaves "
             "| Smallest deletion backdoor, median interval (class) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for (g, f), rs in groups.items():
        sat = [r for r in rs if r["status"] == "SAT"]
        uns = [r for r in rs if r["status"] == "UNSAT"]
        und = len(rs) - len(sat) - len(uns)
        sat_done = [r for r in sat if r["tree_complete"]]
        firsts = [r["first_solution_leaves"] for r in sat if r["first_solution_leaves"] != ""]
        best = []
        for r in rs:
            cand = [(r[f"{t}_upper"], k) for k, t in
                    (("2-CNF", "2cnf"), ("Horn", "horn"), ("dual Horn", "dual_horn"))]
            up, k = min(cand)
            lo = min(r[f"{t}_lower"] for t in ("2cnf", "horn", "dual_horn"))
            best.append((lo, up, k))
        classes = defaultdict(int)
        for _, _, k in best:
            classes[k] += 1
        top = max(classes, key=classes.get)
        unsat_cell = (f"{fmt(med([r['leaves'] for r in uns]))} ({fmt(med([r['depth'] for r in uns]))})"
                      if uns else "-")
        sat_cell = (f"{len(sat_done)} / {len(sat)}, {fmt(med([r['leaves'] for r in sat_done]))}"
                    if sat else "-")
        lines.append(
            f"| {f} | {len(rs)} | {fmt(med([r['n'] for r in rs]))} "
            f"| {len(sat)} / {len(uns)} / {und} | {sum(r['frontier_alone'] for r in rs)} "
            f"| {unsat_cell} | {fmt(med(firsts))} | {sat_cell} "
            f"| {fmt(med([b[0] for b in best]))}–{fmt(med([b[1] for b in best]))} ({top}) |")
    return "\n".join(lines)


def _child(task, queue, target):
    queue.put(target(task))


def schedule(work, workers, target=None, hard=None, on_limit=None):
    """Run target(task) for each task in its own process, killed after `hard`
    seconds; on_limit(task) supplies the row for a killed task."""
    target = run if target is None else target
    hard = HARD_SECONDS if hard is None else hard
    ctx = mp.get_context("spawn")
    results, pending, running = [None] * len(work), list(enumerate(work)), {}
    while pending or running:
        while pending and len(running) < workers:
            i, task = pending.pop(0)
            q = ctx.Queue()
            proc = ctx.Process(target=_child, args=(task, q, target))
            proc.start()
            running[i] = (proc, q, perf_counter())
        for i, (proc, q, began) in list(running.items()):
            try:
                results[i] = q.get(timeout=0.02)
            except Exception:
                if perf_counter() - began < hard and proc.is_alive():
                    continue
                crashed = not proc.is_alive()
                if crashed:
                    try:                    # the result may have arrived just now
                        results[i] = q.get(timeout=1)
                    except Exception:
                        pass
                else:
                    proc.terminate()
                proc.join()
                if results[i] is not None:
                    del running[i]
                    continue
                if on_limit is not None:
                    results[i] = on_limit(work[i])
                    if crashed:
                        results[i]["status"] = "CRASH"
                elif results[i] is None:
                    row = intervals(work[i])
                    row.update(tree_seconds=HARD_SECONDS, status="LIMIT", tree_complete=False,
                               leaves="", depth="", nodes="", frontier_alone=False,
                               leaf_methods="", first_solution_leaves="")
                    if crashed:
                        row["status"] = "CRASH"
                    results[i] = row
                del running[i]
                label = work[i][2] if len(work[i]) > 2 else work[i]
                print(f"{sum(r is not None for r in results)}/{len(work)} "
                      f"{'crash' if crashed else 'limit'} {label}", flush=True)
                continue
            proc.join()
            del running[i]
            done = sum(r is not None for r in results)
            if done % 50 == 0:
                print(f"{done}/{len(work)}", flush=True)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-family", type=int, default=20)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    work = sample(args.per_family)
    rows = schedule(work, args.workers)
    out = HERE / "results"
    with open(out / "backdoors.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    table = summarize(rows)
    (out / "backdoors-summary.md").write_text(table + "\n", encoding="utf-8", newline="\n")
    print(table)


if __name__ == "__main__":
    main()
