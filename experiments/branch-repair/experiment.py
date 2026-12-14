"""Reproduce seven paired configurations. No input labels or exact solver are used by solve()."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
import json
import hashlib
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random
from solver import solve

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
CONFIG = {
    "control1": ("control", 1, None),
    "repair1": ("repair", 1, None),
    "control2": ("control", 2, None),
    "direct2": ("autarky", 2, None),
    "cap1": ("repair", 2, 1),
    "cap5": ("repair", 2, 5),
    "repair2": ("repair", 2, None),
}


def signed_triples(n):
    for i, j, k in combinations(range(1, n + 1), 3):
        for a, b, c in product((-1, 1), repeat=3):
            yield (i * a, j * b, k * c)


def digest(rows):
    return hashlib.sha256(repr(rows).encode("ascii")).hexdigest()


def cases():
    with (ROOT / "cohort.csv").open(newline="") as f:
        remaining = {(int(r["n"]), int(r["id"])): r["sha256"]
                     for r in csv.DictReader(f) if r["previous_limit5"] == "UNKNOWN"}
    assert len(remaining) == 220
    for group, seed, sizes in [("selected", 20261215, (20, 24, 32, 48, 64)),
                               ("fresh", 119731, (64,))]:
        rng = Random(seed)
        for n in sizes:
            pool = list(signed_triples(n))
            for ident in range(1, 101):
                rows = rng.sample(pool, 4 * n)
                if group == "selected":
                    if (n, ident) not in remaining:
                        continue
                    assert digest(rows) == remaining.pop((n, ident))
                yield group, seed, n, ident, rows
    assert not remaining


def run_case(spec):
    group, seed, n, ident, rows = spec
    result = dict(group=group, seed=seed, n=n, id=ident, sha256=digest(rows))
    for name, (mode, level, cap) in CONFIG.items():
        trial = solve(n, rows, mode=mode, level=level, cap=cap)
        result[name] = trial
        control = result[f"control{level}"]
        if control["status"] != "UNKNOWN":
            assert control == trial
        assert trial["trace"][:len(control["trace"])] == control["trace"]
    return result


def run(workers):
    RESULTS.mkdir(exist_ok=True)
    totals = Counter()
    with ProcessPoolExecutor(max_workers=workers) as pool, \
         (RESULTS / "runs.jsonl").open("w", encoding="utf-8", newline="\n") as out:
        for i, result in enumerate(pool.map(run_case, cases()), 1):
            for name in CONFIG:
                totals[result["group"], name, result[name]["status"]] += 1
            print(json.dumps(result, separators=(",", ":")), file=out, flush=True)
            if i % 20 == 0:
                print(f"Ran {i} inputs", flush=True)
    for name, value in sorted(totals.items()):
        print(*name, value)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    run(args.workers)
