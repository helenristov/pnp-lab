"""Revisit earlier LockLab cases as complete SAT decisions, separate from the timed suite."""
import argparse
from collections import Counter
import csv
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys

from locklab import Solver, satisfies
from benchmark import write_table


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def history(repo):
    base = repo / "experiments"
    p = base / "proof-gaps"
    ledger = {row["case"]: row for row in rows(p / "results/ledger.csv")}
    targets = {row["case"] for row in rows(p / "results/41-Lock-Keys.csv")}
    assert len(ledger) == 120 and len(targets) == 41
    for line in (p / "inputs/stalls.jsonl").read_text().splitlines():
        item = json.loads(line)
        n = item["n"]
        name = f'{item["group"]}-{n}-{item["id"]}'
        f = [tuple(c) for c in item["clauses"]]
        assert hashlib.sha256(repr(f).encode("ascii")).hexdigest() == ledger[name]["sha256"]
        # Resume at each stopping point. All earlier commitments remain in force.
        f += [(lit,) for step in item["prefix"] for lit in step]
        status = ledger[name]["final_status"]
        if status == "SAT":
            assert satisfies(f, ledger[name]["direct_key"])
        yield name, 7, "41 stalls" if name in targets else "", n, f, status

    sys.path.insert(0, str(base / "one-dial"))
    import locks
    from verify import Checker
    targets = {x["name"] for x in rows(locks.ROOT / "data/missed-130.csv")}
    assert len(targets) == 130
    for group in ("original", "holdout", "larger"):
        evidence = locks.read(locks.ROOT / f"data/{group}-evidence.jsonl")
        for (name, f), e in zip(locks.formulas(group), evidence, strict=True):
            n = locks.size(name)
            assert name == e["name"] and locks.digest(f) == e["digest"]
            if "impossible" in e:
                Checker(n, f).proof([], e["impossible"])
            else:
                assert satisfies(f, e["words"][0])
            yield name, 11, "130 misses" if name in targets else "", n, f, "UNSAT" if "impossible" in e else "SAT"
    # Reproduce the separate Note 12 test generator, including its clause ordering.
    r = random.Random(12142026)
    triples = [(a*i, b*j, c*k) for i,j,k in combinations(range(1,81), 3)
               for a,b,c in product((1,-1), repeat=3)]
    evidence = locks.read(base / "depth/data/test-evidence.jsonl")
    assert len(evidence) == 100
    for i, e in enumerate(evidence, 1):
        f = r.sample(triples, 320)
        assert e["name"] == f"test-{i:03}" and locks.digest(f) == e["digest"]
        if "impossible" in e:
            Checker(80, f).proof([], e["impossible"])
        else:
            assert satisfies(f, e["words"][0])
        yield e["name"], 12, "", 80, f, "UNSAT" if "impossible" in e else "SAT"


def main():
    if not __debug__:
        sys.exit("Enable assertions for verification.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("replayed.csv"))
    opt = p.parse_args()
    s = Solver()
    results = []
    for name, study, subset, n, f, status in history(opt.repo.resolve()):
        for mode in ("restart", "links", "unified"):
            a = s.solve(n, f, mode)
            assert a["status"] == status, (name, mode)
            results.append(dict(name=name, note=study, subset=subset, n=n, mode=mode,
                                status=status, key=a["key"], **a["work"]))
    assert len(results) == 3 * 720
    assert sum(r["subset"] == "130 misses" for r in results) == 390
    assert sum(r["subset"] == "41 stalls" for r in results) == 123
    for label in (7, 11, 12, "41 stalls", "130 misses"):
        for mode in ("restart", "links", "unified"):
            part = [r for r in results if label in (r["note"], r["subset"]) and r["mode"]==mode]
            print(label, mode, dict(Counter(r["status"] for r in part)),
                  "main splits", sum(r["splits"] for r in part), "proof splits",
                  sum(r["proof_splits"] for r in part), "locks with repairs",
                  sum(bool(r["single_repairs"] + r["guarded_repairs"] + r["block_repairs"]) for r in part))
    write_table(opt.out, results)


if __name__ == "__main__":
    main()
