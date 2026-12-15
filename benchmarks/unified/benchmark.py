"""Compare LockLab configurations and verify the stored answers. Run with Python 3.12 on Linux."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import json
import os
from pathlib import Path
import platform
import random
from statistics import mean, median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from controls import bridge_set
from locklab import FIELDS, HOME, MODES, Solver, satisfies

REV = '1e05826e8bceb878e2ebc70a4a7bb37e1b08c027'
ORDER = 729112933
PUBLIC = "published"
ALL = (PUBLIC,) + MODES
BASE = ("SATLIB", "Parity", "Mixed")
HEADER = ["case", "family", "n", "round", "mode", "status", "ns", "key", "path"] + FIELDS


def load(name, path):
    spec = spec_from_file_location(name, path)
    obj = module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def write_table(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def suite(repo):
    sys.path.insert(0, str(repo / "benchmarks"))
    import cases
    verify = load("truth_check", repo / "benchmarks/verify.py")
    # Replay the existing evidence with a checker. Neither solver sees this data.
    truth = verify.ground_truth(cases.DATA)
    for tag, family, n, f, status in bridge_set():
        assert tag not in truth
        truth[tag] = (family, n, f, status)
    assert len(truth) == len(set(cases.digest(cases.canonical(n, f))
                             for _, n, f, _ in truth.values())) == 2260
    return truth


def schedule(tags, count):
    rng = random.Random(ORDER)
    for rep in range(1, count + 1):
        order = list(tags)
        rng.shuffle(order)
        for tag in order:
            modes = list(ALL)
            rng.shuffle(modes)
            for mode in modes:
                yield rep, tag, mode


def run(repo, out, truth, repeats, work):
    import bench
    core = max(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {core})
    meta = bench.prepare(repo, work)
    public, version = bench.adapter("xor-direct", work)
    assert not {"pysat", "pycryptosat"}.intersection(sys.modules)
    native = Solver()
    source = {p.name: sha256(p.read_bytes()).hexdigest() for p in [
        HOME / "locklab.cpp", HOME / "locklab.py", HOME / "controls.py", Path(__file__),
        repo / "benchmarks/bench.py", repo / "benchmarks/cases.py"]}
    env = dict(repo_snapshot=REV, published=version, baseline_build=meta,
               cpu=next((x.split(":", 1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines()
                         if x.startswith("model name")), "unknown"),
               python=platform.python_version(), platform=platform.platform(),
               core=core, rounds=repeats, order_seed=ORDER, sha256=source)
    (out / "environment.json").write_text(json.dumps(env, indent=2)+"\n")
    for a in ([(1, 2, 3)], [(1, 2, 3), (-1, -2, -3)]):
        for m in MODES:
            assert native.solve(3, a, m)["status"] == "SAT"
        assert public(3, a)[0] == "SAT"
    last = 0
    with gzip.open(out / "runs.csv.gz", "wt", newline="", compresslevel=4) as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADER)
        for rep, tag, mode in schedule(truth, repeats):
            if rep != last:
                print("Round", rep, flush=True)
                last = rep
            family, n, f, expected = truth[tag]
            if mode == PUBLIC:
                start = perf_counter_ns()
                status, key, path = public(n, f)
                ns = perf_counter_ns()-start
                counters = [""] * len(FIELDS)
            else:
                start = perf_counter_ns()
                result = native.solve(n, f, mode)
                ns = perf_counter_ns()-start
                status, key = result["status"], result["key"]
                path = "algebra" if result["work"]["algebra_finished"] else "search"
                counters = list(result["work"].values())
            assert status == expected and ns > 0, (tag, mode, expected, status)
            assert (key is None and status == "UNSAT") or (status == "SAT" and satisfies(f, key))
            writer.writerow([tag, family, n, rep, mode, status, ns, key, path] + counters)
    assert not {"pysat", "pycryptosat"}.intersection(sys.modules)


def summarize(folder, truth):
    env = json.loads((folder / "environment.json").read_text())
    assert env["order_seed"] == ORDER
    samples, counters, paths = defaultdict(list), {}, {}
    with gzip.open(folder / "runs.csv.gz", "rt", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == HEADER
        for rep, tag, mode in schedule(truth, env["rounds"]):
            row = next(reader)
            family, n, f, expected = truth[tag]
            assert (tag, mode, str(rep), family, str(n), expected) == tuple(
                row[k] for k in ("case", "mode", "round", "family", "n", "status"))
            key = row["key"]
            if expected == "SAT":
                assert len(key) == n and set(key) <= set("01") and satisfies(f, key)
            else:
                assert not key
            assert int(row["ns"]) > 0
            pair = tag, mode
            samples[pair].append(int(row["ns"]))
            vals = {x: int(row[x]) for x in FIELDS} if mode != PUBLIC else {}
            assert counters.setdefault(pair, vals) == vals
            assert paths.setdefault(pair, row["path"]) == row["path"]
        assert next(reader, None) is None
    tm = {x: median(v)/1e6 for x, v in samples.items()}
    output = []
    for name in ("Published set", *BASE, "Bridge", "Bridge SAT", "Bridge UNSAT"):
        tags = [t for t, (g, n, f, status) in truth.items() if
                (name == "Published set" and g in BASE) or name == g or name == g+" "+status]
        for mode in ALL:
            times = [tm[t, mode] for t in tags]
            total = Counter()
            n_repaired = 0
            for t in tags:
                c = counters[t, mode]
                total.update(c)
                n_repaired += int(any(c.get(x, 0) for x in ("single_repairs", "block_repairs", "guarded_repairs")))
            row = dict(suite=name, mode=mode, locks=len(tags),
                       SAT=sum(truth[t][3]=="SAT" for t in tags), UNSAT=sum(truth[t][3]=="UNSAT" for t in tags),
                       median_ms=round(median(times), 6), mean_ms=round(mean(times), 6),
                       sum_ms=round(sum(times), 4),
                       faster_than_published=sum(tm[t, mode]<tm[t, PUBLIC] for t in tags),
                       faster_than_restart=sum(tm[t, mode]<tm[t, "restart"] for t in tags),
                       algebra_only=sum(paths[t, mode] in ("xor", "algebra") for t in tags),
                       locks_with_repairs=n_repaired if mode != PUBLIC else "")
            row.update({k: total[k] if mode != PUBLIC else "" for k in FIELDS if k not in ("initial_rank","algebra_finished","max_depth")})
            output.append(row)
    print("Verified", len(samples)*env["rounds"], "outcomes and keys.")
    return output


def main():
    if not __debug__:
        sys.exit("Run with assertions enabled.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--out", type=Path, default=HOME / "rerun")
    p.add_argument("--verify", type=Path, help="Check a previous run instead of solving")
    p.add_argument("--rounds", type=int, default=5)
    args = p.parse_args()
    repo = args.repo.resolve()
    truth = suite(repo)
    if args.verify:
        import cases
        rows = summarize(args.verify, truth)
        want = [{k: str(v) for k, v in row.items()} for row in rows]
        assert cases.csv_rows(args.verify / "summary.csv") == want
        print("Summary verified.")
        return
    assert args.rounds > 0
    args.out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as root:
        run(repo, args.out, truth, args.rounds, Path(root))
    write_table(args.out / "summary.csv", summarize(args.out, truth))


if __name__ == "__main__":
    main()
