"""Run or verify the ten-way comparison using the original nine-way protocol.

The original benchmark runner is kept byte-identical so the earlier run stays
reproducible. Register the extra adapter in this process and in spawned workers.
"""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import sys
import tempfile

import bench
import cases
import summarize

B = cases.HERE
ROOT = B.parent
SOLVER = B / "unified"
TEMPLATE = SOLVER / "competition"
OUT = TEMPLATE / "results"
EXTRA = ("compare_unified.py", "unified/locklab.py", "unified/locklab.cpp")
OLD_ADAPTER = bench.adapter


def adapter(name, root):
    if name != "unified":
        return OLD_ADAPTER(name, root)
    sys.path.insert(0, str(SOLVER))
    from locklab import Solver
    solver = Solver()  # compile before the warm-up, outside the timer

    def run(n, clauses):
        result = solver.solve(n, clauses)
        path = "xor" if result["work"]["algebra_finished"] else "search"
        return result["status"], result["key"], path

    return run, "LockLab Unified 1.0 (C++17, Python wrapper, no external solver)"


# bench.worker is the unchanged multiprocessing entry point. The order of its
# original first four modes matters to the published adapter.
bench.MODES = [*bench.MODES, "unified"]
bench.adapter = adapter
summarize.NAMES = {**summarize.NAMES, "unified": "LockLab Unified"}
summarize.HERE = TEMPLATE


def measure(out, repeats, smoke):
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as d:
        bench.run(ROOT, out, Path(d), repeats, smoke)
    log = out / "runs.csv"
    with log.open("rb") as source, gzip.GzipFile(filename=str(log)+".gz", mode="wb", mtime=0) as target:
        shutil.copyfileobj(source, target)
    log.unlink()
    file = out / "environment.json"
    env = json.loads(file.read_text())
    for path in EXTRA:
        env["code_sha256"][path] = cases.digest((B/path).read_bytes())
    env["baseline_snapshot"] = "1e05826e8bceb878e2ebc70a4a7bb37e1b08c027"
    file.write_text(json.dumps(env, indent=2)+"\n")
    if not smoke:
        summarize.aggregate(out)
        check(out)


def check(folder):
    import verify  # delayed so the original solver can import its own verifier
    env = json.loads((folder/"environment.json").read_text())
    assert list(env["versions"]) == bench.MODES and env["repeats"] > 0
    assert env["timeout_s"] == bench.TIMEOUT and env["limit_bytes"] == bench.LIMIT
    assert env["order_seed"] == bench.ORDER_SEED and set(env["code_sha256"]) == {"bench.py","cases.py",*EXTRA}
    for rel, sha in env["source_sha256"].items():
        assert cases.digest((ROOT/"experiments"/rel).read_bytes()) == sha
    truth = verify.ground_truth(cases.DATA)
    verify.runs(folder, truth)
    with tempfile.TemporaryDirectory() as d:
        summarize.aggregate(folder, destination=Path(d), quiet=True)
        for name in ("by_case.csv", "paired.csv", "summary.csv", "Lock-Lab-Scorecard.html"):
            assert (folder/name).read_bytes() == (Path(d)/name).read_bytes(), name
    print("Ten-way tables and scorecard reproduced exactly.")


def main():
    if not __debug__:
        sys.exit("Run with assertions enabled.")
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--run", type=Path, metavar="NEW_DIRECTORY")
    group.add_argument("--verify", type=Path, metavar="RESULTS", default=OUT)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--repeats", type=int, default=5)
    args = p.parse_args()
    if args.repeats < 1 or (args.smoke and args.run is None):
        p.error("Choose positive repeats. Smoke mode requires --run.")
    if args.run:
        measure(args.run, args.repeats, args.smoke)
    else:
        check(args.verify)


if __name__ == "__main__":
    main()
