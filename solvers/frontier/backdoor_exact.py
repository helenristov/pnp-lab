"""Exact smallest deletion backdoors on the benchmark sample. See BACKDOORS.md.

    python solvers/frontier/backdoor_exact.py [--per-family 40] [--workers 6]

Uses the same formulas as backdoor_measure.py. For 2-CNF, Horn and dual Horn,
runs exact_backdoor with a node budget (20,000 for 2-CNF, 200,000 otherwise), stopping each formula after
HARD_SECONDS. Writes results/backdoors-exact.csv and -summary.md.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from backdoor import CLASSES, exact_backdoor      # noqa: E402
from backdoor_measure import sample, schedule      # noqa: E402

MAX_NODES = 200_000      # Horn and dual Horn
MAX_NODES_2CNF = 20_000  # 2-CNF branches three ways with a weaker bound
HARD_SECONDS = 180


def run(task):
    group, family, name, n, clauses = task
    row = dict(group=group, family=family, name=name, n=n)
    for kind in CLASSES:
        tag = kind.replace(" ", "_").replace("-", "").lower()
        d = exact_backdoor(n, clauses, kind,
                           max_nodes=MAX_NODES_2CNF if kind == "2-CNF" else MAX_NODES)
        row[f"{tag}_exact"] = d["exact"]
        row[f"{tag}_lower"], row[f"{tag}_upper"] = d["lower"], d["upper"]
    return row


def on_limit(task):
    group, family, name, n, _ = task
    row = dict(group=group, family=family, name=name, n=n)
    for kind in CLASSES:
        tag = kind.replace(" ", "_").replace("-", "").lower()
        row.update({f"{tag}_exact": "", f"{tag}_lower": "", f"{tag}_upper": ""})
    return row


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["family"]].append(r)
    head = "| Family | Median n |" + "".join(f" {k}: exact / formulas, median size |" for k in CLASSES)
    lines = [head, "|---|---:|" + "---:|" * len(CLASSES)]
    for f, rs in groups.items():
        cells = []
        for kind in CLASSES:
            tag = kind.replace(" ", "_").replace("-", "").lower()
            ex = [r[f"{tag}_upper"] for r in rs if r[f"{tag}_exact"] is True]
            med = f"{statistics.median(ex):g}" if ex else "-"
            cells.append(f" {len(ex)} / {len(rs)}, {med} |")
        lines.append(f"| {f} | {statistics.median(r['n'] for r in rs):g} |" + "".join(cells))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-family", type=int, default=40)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    work = sample(args.per_family)
    rows = schedule(work, args.workers, target=run, hard=HARD_SECONDS, on_limit=on_limit)
    out = HERE / "results"
    with open(out / "backdoors-exact.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    table = summarize(rows)
    (out / "backdoors-exact-summary.md").write_text(table + "\n", encoding="utf-8", newline="\n")
    print(table)


if __name__ == "__main__":
    main()
