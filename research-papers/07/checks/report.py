"""Recompute the working paper's counts from two completed replays."""
from collections import Counter
from pathlib import Path
import csv
import json

def read(name):
    with Path(name).open(newline="") as fp:
        return list(csv.DictReader(fp))

main, extra = read("observations.csv"), read("branches.csv")
if (len(main),len(extra)) != (9342,96):
    raise ValueError("Unexpected panel lengths")
rows = main+extra
if any(r["actual"]!=r["expected"] for r in rows):
    raise ValueError("Decision mismatch")
counts = {}
for row in rows:
    c=counts.setdefault(row["solver"],Counter())
    c["calls"]+=1
    c[("fallback_" if row.get("path","fallback")=="fallback" else "scc_")+row["actual"]]+=1
    c["runs_with_main_splits"]+=int(int(row["splits"])>0)
totals=sum(counts.values(), Counter())
if totals != Counter(calls=9438,scc_SAT=1050,scc_UNSAT=54,fallback_SAT=8060,
                     fallback_UNSAT=274,runs_with_main_splits=82):
    raise ValueError("Different aggregate results. Inspect the row-level logs.")
for row in extra:
    if row["groups"]=="12" and row["expected"]=="UNSAT":
        if int(row["nodes"]) != (1 if row["solver"].endswith("+rewrite") else 8191):
            raise ValueError("53-variable branching result changed")
repairs = {k:sum(int(x[k]) for x in main)
           for k in ["single_repairs","block_repairs","guarded_repairs"]}
result = dict(configurations=counts,all_runs=totals,truth_table_repairs=repairs,
              primary_calls=len(main),supplementary_calls=len(extra))
print(json.dumps(result, indent=2, sort_keys=True))
