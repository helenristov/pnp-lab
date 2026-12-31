"""Rebuild the archived counts in the backdoor note and chart the 120 scaling cases.
Run from the unpacked package with python3 -B reconcile.py /path/to/pnp-lab.
The two experiments are separate. A LIMIT always remains a LIMIT.
"""
import csv
import hashlib
import io
import zipfile
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
here = Path(__file__).resolve().parent
frontier = Path(sys.argv[1]).resolve() / "solvers" / "frontier"
sys.path.insert(0, str(frontier))
from families import random_3sat

bundle = here / "LockLab-426-Checks.zip"

def records(path):
    # In the repository view, the large captures live inside the adjacent ZIP.
    if not path.exists() and bundle.is_file() and path.is_relative_to(here):
        name = "LockLab-426/" + path.relative_to(here).as_posix()
        with zipfile.ZipFile(bundle) as z:
            return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8"))))
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def unique(rows, fields):
    data = {tuple(row[f] for f in fields): row for row in rows}
    assert len(data) == len(rows), fields
    return data

results = frontier / "results"
identity = ("group", "family", "name", "n")
sample = unique(records(results / "backdoors.csv"), identity)
exact = unique(records(results / "backdoors-exact.csv"), identity)
runs = unique(records(results / "runs.csv"), identity)
assert len(sample) == 725 and sample.keys() == exact.keys()
before, after, gains = Counter(), Counter(), Counter()
for key, row in sample.items():
    original = runs[key]
    assert row["m"] == original["m"]
    direct, tree = original["frontier"], row["status"]
    assert (row["frontier_alone"] == "True") == (direct != "UNKNOWN")
    before[direct] += 1
    after[tree] += 1
    if direct != "UNKNOWN":
        assert tree == direct
    elif tree in {"SAT", "UNSAT"}:
        gains[tree] += 1
assert before == dict(SAT=273, UNSAT=160, UNKNOWN=292)
assert after == dict(SAT=465, UNSAT=258, LIMIT=2)
assert gains == dict(SAT=192, UNSAT=98)
print("725-case sample", dict(before), dict(after), "additional", dict(gains))
for kind, count, improved in [("horn",632,507),("dual_horn",625,504),("2cnf",95,59)]:
    known = [k for k in sample if exact[k][kind+"_exact"] == "True"]
    assert len(known) == count
    assert sum(int(sample[k][kind+"_upper"]) > int(exact[k][kind+"_upper"]) for k in known) == improved
    for k in known:
        assert int(sample[k][kind+"_lower"]) <= int(exact[k][kind+"_upper"]) <= int(sample[k][kind+"_upper"])
    print(kind, "exact", count, "smaller than greedy", improved)
for family, leaves, calls in [("SATLIB",4.5,8),("ratio 4.26",40,79)]:
    selected = [r for r in sample.values() if r["family"] == family and r["status"] == "UNSAT"]
    assert median(int(r["leaves"]) for r in selected) == leaves
    assert median(int(r["nodes"]) for r in selected) == calls

tree = unique(records(results / "backdoor-scaling.csv"), ("n","seed"))
native = unique(records(here / "native.csv"), ("n","s"))
reference = unique(records(here / "reference" / "z3.csv"), ("n","s"))
archived = unique(records(here / "archive_tree_comparison.csv"), ("n","seed"))
assert len(tree) == 120 and tree.keys() == archived.keys()
out = []
for key, row in tree.items():
    n, s = map(int,key)
    seed = 7_000_000 + 1000*n + s
    _, cnf = random_3sat(n,4.26,seed)
    digest = hashlib.sha256(json.dumps([n,cnf], separators=(",",":")).encode()).hexdigest()
    assert digest == native[key]["input_sha256"] == reference[key]["input_sha256"]
    assert len(cnf) == int(row["m"])
    assert row.items() <= archived[key].items()
    verdict = native[key]["status"]
    assert verdict == archived[key]["native_status"] == reference[key]["z3"]
    assert row["status"] in (verdict, "LIMIT")
    out.append(dict(n=n,seed_index=s,generator_seed=seed,clauses=len(cnf),
                    archived_tree=row["status"],native=verdict,z3=reference[key]["z3"],
                    reconstructed_sha256=digest))
assert Counter(r["archived_tree"] for r in out) == dict(SAT=67, UNSAT=40, LIMIT=13)
limits = [r for r in out if r["archived_tree"]=="LIMIT"]
assert [(r["n"],r["seed_index"]) for r in limits if r["native"]=="SAT"] == [(175,13)]
assert {r["seed_index"] for r in limits if r["n"]==150} == {6,15}
for n, expected in [(150,(12,6,0,2)),(175,(9,0,1,10))]:
    rows = [r for r in out if r["n"]==n]
    counts = Counter((r["archived_tree"],r["native"]) for r in rows)
    assert tuple(counts[k] for k in [("SAT","SAT"),("UNSAT","UNSAT"),("LIMIT","SAT"),("LIMIT","UNSAT")]) == expected
    print(n,dict(counts))
if bundle.is_file():
    expected = [{k:str(v) for k,v in r.items()} for r in out]
    assert records(here/"reconciliation.csv") == expected
    print("Verified all 120 published records")
else:
    with (here/"reconciliation.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f,fieldnames=out[0],lineterminator="\n")
        w.writeheader()
        w.writerows(out)
