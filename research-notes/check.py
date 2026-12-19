"""Verify frozen archives and recompute the Note 34–35 completion counts."""
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
papers = root / "research-notes"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_runs(package, paths, size, expected, group=None, label=None):
    runs = defaultdict(dict)
    labels = {}
    modes = ("Fast", "Wide", "MiniSat22", "Glucose42")
    for path in paths:
        with package.open(path) as stream:
            for row in csv.DictReader(io.TextIOWrapper(stream)):
                if group == "SATLIB" and row["group"] not in {"CBS", "BMS", "RTI"}:
                    continue
                if group not in (None, "SATLIB") and row["group"] != group:
                    continue
                if label and row["label"] != label:
                    continue
                key = row["id"], row["mode"]
                rep = int(row["rep"])
                require(rep not in runs[key], key)
                require(row["status"] in (row["label"], "timeout"), key)
                require(labels.setdefault(key[0], row["label"]) == row["label"], key)
                runs[key][rep] = row["status"] != "timeout"
    require(len(labels) == size and len(runs) == 4 * size, paths)
    counts = []
    for mode in modes:
        trials = [runs[k, mode] for k in labels]
        require(all(set(x) == {0, 1, 2} for x in trials), mode)
        counts.append(sum(all(x.values()) for x in trials))
    require(counts == expected, (counts, expected))
    print(group or paths[0], label or "all", size, counts)


for line in (papers / "SHA256SUMS").read_text().splitlines():
    digest, path = line.split(maxsplit=1)
    require(hashlib.sha256((root / path).read_bytes()).hexdigest() == digest, path)
    if path.endswith(".zip"):
        with ZipFile(root / path) as package:
            require(package.testzip() is None, path)
            for entry in package.read("SHA256SUMS").decode().splitlines():
                sha, member = entry.split(maxsplit=1)
                require(hashlib.sha256(package.read(member.removeprefix("./"))).hexdigest() == sha, member)
print("Checksums verified. Order: Native, Native+, MiniSat 2.2, Glucose 4.2")
with ZipFile(papers / "LockLab-AIM-Timeout.zip") as z:
    for log in ("pass1/runs.csv", "runs.csv"):
        check_runs(z, [log], 657, [656, 657, 657, 657])
with ZipFile(papers / "LockLab-Fresh-Benchmark.zip") as z:
    for name in z.namelist():
        if name in ("fast.py", "candidate.py", "pack.cpp") or (
            name.startswith("engine/") and name.endswith((".py", ".cpp", ".hpp"))
        ):
            require((root / "solvers" / name).read_bytes() == z.read(name), name)
    for filename in ("bench.py", "analyze.py", "follow_summary.py", "replay.py", "versions.txt"):
        source = papers / filename
        require(source.read_bytes() == z.read(source.name), source.name)
    logs = [f"worker{i}.csv" for i in range(7)]
    check_runs(z, logs, 208, [208, 207, 199, 197])
    check_runs(z, logs, 80, [80] * 4, "SATLIB")
    follow = ["followup/" + name for name in logs]
    check_runs(z, follow, 12, [12, 12, 3, 2], "Random250")
    check_runs(z, follow, 24, [21, 21, 9, 7], "Confirm")
    check_runs(z, follow, 10, [8, 8, 0, 0], "Confirm", "UNSAT")
