"""Audit the saved data, or rerun each note in a clean temporary directory."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from zipfile import ZipFile
from tempfile import TemporaryDirectory

EXPERIMENTS = Path(__file__).resolve().parent / "experiments"
ALGEBRA = EXPERIMENTS / "algebraic"
SAFE = EXPERIMENTS / "safe-dial"
GROUPS = EXPERIMENTS / "safe-groups"
LINKS = EXPERIMENTS / "hidden-links"
REPAIR = EXPERIMENTS / "branch-repair"
GAPS = EXPERIMENTS / "proof-gaps"
CONDITIONAL = EXPERIMENTS / "conditional-repairs"
BOUNDS = EXPERIMENTS / "safe-turns"
COMPACT = EXPERIMENTS / "compact-repairs"
ONE_DIAL = EXPERIMENTS / "one-dial"
DEPTH = EXPERIMENTS / "depth"


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_key(formula, n, bits):
    assert len(bits) == n and set(bits) <= {"0", "1"}
    for clause in formula:
        assert any((bits[abs(lit) - 1] == "1") == (lit > 0) for lit in clause)


def audit():
    """Replay the two random streams and check witnesses without trusting solver code."""
    assert (ALGEBRA / "algebraic_lock.py").read_bytes() == (SAFE / "algebraic_lock.py").read_bytes()
    for path in (ALGEBRA / "results").glob("*.cnf"):
        assert path.read_bytes() == (SAFE / "instances" / path.name).read_bytes(), path
    sample = read_rows(SAFE / "results/sample.csv")
    assert len(sample) == 1000
    checks = 0
    totals = Counter()
    for name, seed, sizes in [
        ("original", 20261213, range(4, 10)),
        ("larger", 20261214, (10, 12, 14, 16)),
    ]:
        rows = read_rows(ALGEBRA / "results" / (name + ".csv"))
        assert len(rows) == 100 * len(sizes)
        rng = Random(seed)
        for position, n in enumerate(sizes):
            pool = [tuple(i * s for i, s in zip(indices, signs))
                    for indices in combinations(range(1, n + 1), 3)
                    for signs in product((-1, 1), repeat=3)]
            for index in range(1, 101):
                f = rng.sample(pool, 4 * n)
                row = rows[100 * position + index - 1]
                other = sample[checks]
                assert (int(row["n"]), int(row["id"])) == (n, index)
                assert (int(other["n"]), int(other["index"])) == (n, index)
                assert sha256(repr(f).encode()).hexdigest() == row["sha256"], (n, index)
                assert int(row["solutions"]) == int(other["models"])
                sat = int(row["solutions"]) > 0
                status = "SAT" if sat else "UNSAT"
                assert other["probe"] == status
                if sat:
                    check_key(f, n, other["key"])
                else:
                    assert not other["key"]
                for degree in ("degree3", "degree4"):
                    stage, bits = row[degree], row[degree + "_key"]
                    if stage in ("direct", "conditioned"):
                        assert sat
                        check_key(f, n, bits)
                    else:
                        assert not bits
                        assert (stage == "inconclusive" or
                                (stage == "derived 1 = 0" and not sat))
                    if degree == "degree4":
                        assert stage != "inconclusive"
                totals[status] += 1
                checks += 1
    assert checks == 1000 and totals == {"SAT": 810, "UNSAT": 190}
    print("Saved runs agree on 1,000 formulas. Verified hashes and all stored sample keys.", flush=True)
    print("810 SAT and 190 UNSAT. Use --full to recompute the counts and refutations.", flush=True)


def run(directory, *args):
    print("Running", directory.name, *args, flush=True)
    subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=directory, check=True)


def audit_groups():
    """Cross-check the fourth note against the earlier inputs and the reported counts."""
    for src in [SAFE / "algebraic_lock.py", SAFE / "probe.py", *(SAFE / "instances").glob("*.cnf")]:
        dest = GROUPS / src.relative_to(SAFE)
        assert src.read_bytes() == dest.read_bytes(), dest
    earlier = read_rows(ALGEBRA / "results/original.csv") + read_rows(ALGEBRA / "results/larger.csv")
    reference = read_rows(GROUPS / "instances/reference.csv")
    rows = read_rows(GROUPS / "results/sample.csv")
    assert len(reference) == len(earlier) == 1000 and len(rows) == 1500
    for original, expected, actual in zip(earlier, reference, rows[:1000], strict=True):
        for field in ("n", "id", "sha256", "solutions"):
            assert original[field] == expected[field] == actual[field], (actual["n"], actual["id"])
    assert sum(int(row["solutions"]) > 0 for row in rows) == 1231
    assert sum(int(row["all_removed"]) == 4 * int(row["n"]) for row in rows) == 197
    larger = [row for row in rows if int(row["n"]) >= 10]
    assert len(larger) == 900
    assert all(row["all_removed"] == row["pure_removed"] for row in larger)
    assert sum(int(row["all_removed"]) > 0 for row in larger) == 101
    controls = json.loads((GROUPS / "results/controls.json").read_text(encoding="utf-8"))
    ring = controls["equal6"]
    assert ring["verified_keys"] == ["000000", "111111"]
    assert ring["full"]["status"] == "UNKNOWN"
    assert ring["with_cap_six"]["key"] in ring["verified_keys"]
    run(GROUPS, "check.py")
    print("Checked the safe-group sample of 1,500 formulas and the six-dial ring.", flush=True)


def audit_links():
    """The detector receives exactly the old locks and all 1,500 unplanted formulas."""
    for src in [GROUPS / "safe_groups.py", *(GROUPS / "instances").glob("*.cnf")]:
        dest = LINKS / src.relative_to(GROUPS)
        assert src.read_bytes() == dest.read_bytes(), dest
    old = read_rows(GROUPS / "results/sample.csv")
    ref = read_rows(LINKS / "instances/reference.csv")
    current = read_rows(LINKS / "results/trials.csv")
    assert len(current) == 1500
    for a, b, c in zip(old, ref, current, strict=True):
        for field in ("n", "id", "sha256", "solutions"):
            assert a[field] == b[field] == c[field], (field, c["n"], c["id"])
    assert Counter(row["split_status"] for row in current) == {"SAT": 999, "UNSAT": 251, "UNKNOWN": 250}
    for subset, truth, hits in [(current, 9826, 4682), ([r for r in current if r["n"] == "64"], 2229, 0)]:
        assert sum(int(r["true_pairs"]) for r in subset) == truth
        assert sum(int(r["split_pairs"]) for r in subset) == hits
    run(LINKS, "check.py")
    print("Checked Note 05 against Note 04 and replayed three large proofs.", flush=True)


def repair_summary(directory):
    result = subprocess.run([sys.executable, "-B", "-X", "utf8", "summary.py"],
                            cwd=directory, check=True, stdout=subprocess.PIPE, text=True)
    return result.stdout


def audit_repairs():
    run(REPAIR, "tests.py")
    run(REPAIR, "check.py")
    assert repair_summary(REPAIR) == (REPAIR / "results/summary.txt").read_text(encoding="utf-8")


def audit_followup():
    """Check that Note 07 resumes exactly the 120 undecided Note 06 runs."""
    audit = {r["sha256"]: int(r["solutions"]) for r in read_rows(REPAIR / "results/audit.csv")
             if r["mode"] == "repair2" and r["status"] == "UNKNOWN"}
    with (REPAIR / "results/runs.jsonl").open(encoding="utf-8") as stream:
        previous = [v for v in map(json.loads, stream) if v["repair2"]["status"] == "UNKNOWN"]
    with (GAPS / "inputs/stalls.jsonl").open(encoding="utf-8") as stream:
        for old, current in zip(previous, map(json.loads, stream), strict=True):
            assert all(old[k] == current[k] for k in ("group", "n", "id", "sha256"))
            assert current["prefix"] == [t["values"] for t in old["repair2"]["trace"]]
    ledger = read_rows(GAPS / "results/ledger.csv")
    assert len(previous) == len(audit) == len(ledger) == 120
    assert audit == {r["sha256"]: int(r["original_keys"]) for r in ledger}
    run(GAPS, "verify_keys.py")
    print("Note 07 matches all 120 stopping points from Note 06.", flush=True)


def audit_bounds():
    """Check Note 09 on the same inputs as Note 08, then replay both trees."""
    for name in ("challenge.cnf", "barrier.cnf", "new-inputs.jsonl"):
        assert (BOUNDS / "inputs" / name).read_bytes() == (CONDITIONAL / "final" / name).read_bytes(), name
    run(BOUNDS, "demo.py")


def audit_latest():
    """Check the overlapping batches, replay the certificates and verify the totals."""
    for name in ("challenge.cnf", "barrier.cnf", "new-inputs.jsonl"):
        assert (BOUNDS / "inputs" / name).read_bytes() == (COMPACT / "inputs" / name).read_bytes(), name
    assert (BOUNDS / "data/core.cnf").read_bytes() == (COMPACT / "inputs/core.cnf").read_bytes()
    assert (COMPACT / "inputs/new-inputs.jsonl").read_bytes() == (ONE_DIAL / "inputs/prior.jsonl").read_bytes()
    assert (COMPACT / "data/proofs.jsonl").read_bytes() == (ONE_DIAL / "inputs/note10.jsonl").read_bytes()
    for line in (ONE_DIAL / "frozen.sha256").read_text().splitlines():
        digest, filename = line.split()
        assert sha256((ONE_DIAL / filename).read_bytes()).hexdigest() == digest, filename
    run(COMPACT, "check.py")
    run(COMPACT, "stretch.py")
    run(ONE_DIAL, "check.py")
    run(ONE_DIAL, "controls.py")
    report = json.loads((ONE_DIAL / "data/summary.json").read_text(encoding="utf-8"))
    counts = [(b["total"], b["sat"], b["eligible"], b["local8"]["covered"],
               b["global8"]["covered"], b["global9"]["covered"])
              for b in (report[group] for group in ("original", "holdout", "larger"))]
    assert counts == [(300, 269, 266, 136, 262, 266), (100, 88, 88, 44, 87, 87),
                      (100, 92, 89, 31, 72, 85)]
    misses = report["original_misses"]
    assert misses["total"] == misses["global9"]["covered"] == 130
    assert misses["structure"] == {"forced_support": 79, "pair_needed": 51}
    assert misses["global9"]["few"]["before_any_key"] == {"two_sided": 32, "forced": 60}
    assert misses["global9"]["id"]["before_any_key"]["two_sided"] == 9
    print("Notes 10 and 11 agree on 300 inputs. Checked 130 prior misses and 200 fresh cases.", flush=True)


def audit_depth():
    """Match Note 12 to its source cases, frozen baseline and standalone release."""
    for name in ("locks.py", "search.py", "verify.py", "audit.py", "certify.py", "inputs/prior.jsonl"):
        assert (DEPTH / "baseline" / name).read_bytes() == (ONE_DIAL / name).read_bytes(), name
    summary = json.loads((ONE_DIAL / "data/summary.json").read_text(encoding="utf-8"))
    expected = []
    for batch in ("holdout", "larger"):
        misses = summary[batch]["failures"]
        lines = (ONE_DIAL / "data" / f"{batch}-evidence.jsonl").read_bytes().splitlines()
        expected.extend(line for line in lines if json.loads(line)["name"] in misses)
    assert len(expected) == 5
    assert expected == (DEPTH / "baseline/inputs/five-evidence.jsonl").read_bytes().splitlines()
    results = json.loads((DEPTH / "data/comparison.json").read_text(encoding="utf-8"))
    for group, totals in (("diagnostic", (5, 5, 5, 0, 5)), ("fresh", (100, 89, 89, 86, 89))):
        fields = ("count", "sat", "eligible", "old_hit", "retry_hit")
        assert tuple(results[group][key] for key in fields) == totals
    root = EXPERIMENTS.parent
    with ZipFile(root / "downloads/Depth-Experiments.zip") as bundle:
        manifest = bundle.read("depth/SHA256SUMS.txt").decode().splitlines()
        assert len(manifest) + 1 == len(bundle.namelist())
        for line in manifest:
            digest, name = line.split("  ", 1)
            contents = bundle.read("depth/" + name)
            assert sha256(contents).hexdigest() == digest, name
            # Web links and typesetting paths differ in the repository.
            if name not in ("proofs.md", "README.md", "paper.py"):
                local = root / "research-notes" / name if name.endswith(".pdf") else DEPTH / name
                assert contents == local.read_bytes(), name
    print("Depth study matches the five Note 11 cases, source files and standalone results.", flush=True)


def reproduce(native=False):
    with TemporaryDirectory(prefix="pnp-lab-") as folder:
        work = Path(folder) / "experiments"
        shutil.copytree(EXPERIMENTS, work, ignore=shutil.ignore_patterns("results", "__pycache__", "fast.so"))
        if native:
            # Compile only in the temporary workspace. Never replace a user's binary.
            hidden = work / "hidden-links"
            subprocess.run(["c++", "-std=c++17", "-O3", "sweep.cpp", "-o", "sweep"],
                           cwd=hidden, check=True)
        a, s = work / "algebraic", work / "safe-dial"
        run(a, "orientation.py")
        run(a, "reproduce.py")
        run(s, "check.py", "edge", "examples", "blocks", "sample", "scan")
        run(s, "geometry.py")
        run(work / "safe-groups", "study.py")
        run(work / "safe-groups", "trials.py")
        run(work / "hidden-links", "study.py")
        run(work / "hidden-links", "trials.py")
        repair = work / "branch-repair"
        run(repair, "screen.py")
        run(repair, "experiment.py", "--workers", "4")
        run(repair, "audit.py")
        run(repair, "check.py")
        (repair / "results/summary.txt").write_text(repair_summary(repair), encoding="utf-8")
        # Reconstruct the follow-up inputs from the newly generated traces.
        run(work / GAPS.name, "prepare.py", str(work.parent))
        expected = {p.relative_to(EXPERIMENTS) for p in EXPERIMENTS.glob("*/results/*")
                    if p.is_file() and p.parent.parent != GAPS}
        generated = {p.relative_to(work) for p in work.glob("*/results/*") if p.is_file()}
        assert expected == generated, expected ^ generated
        for rel in sorted(expected):
            # Permit platform-specific line endings. All result files are text.
            assert (work / rel).read_text(encoding="utf-8") == (EXPERIMENTS / rel).read_text(encoding="utf-8"), rel
        print(f"Notes 01-06 matched {len(expected)} regenerated result files.", flush=True)
    # Note 07 has its own isolated runner and can also be reproduced independently.
    run(GAPS, "reproduce.py", "--workers", "4", *(["--native"] if native else []))
    more = sum(p.is_file() for p in (GAPS / "results").iterdir())
    run(CONDITIONAL, "reproduce.py", "--workers", "4", *(["--native"] if native else []))
    count = len(list((CONDITIONAL / "final").glob("*"))) - (0 if native else 2)
    run(BOUNDS, "check.py")
    # Two discovered trees, previous.json, replay.json, results.json and six generated CNFs.
    bounds = len(list((BOUNDS / "data").glob("*.cnf"))) + 5
    run(COMPACT, "check.py", "--full")
    run(ONE_DIAL, "check.py", "--full")
    latest = sum(p.is_file() for study in (COMPACT, ONE_DIAL) for p in (study / "data").iterdir())
    assert latest == 23
    run(DEPTH, "check.py", "--rerun", "--workers", "4")
    depth_count = sum(p.is_file() for p in (DEPTH / "data").iterdir())
    assert depth_count == 13
    print(f"All {len(expected) + more + count + bounds + latest + depth_count} regenerated result files match.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions. Remove -O or PYTHONOPTIMIZE.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--full", action="store_true", help="Rerun the experiments, including the 28-dial scan.")
    cli.add_argument("--native", action="store_true",
                     help="With --full, compile the temporary C++17 accelerators and guard audits on Linux.")
    args = cli.parse_args()
    if args.native and not args.full:
        cli.error("--native requires --full")
    if args.native and (not sys.platform.startswith("linux") or not shutil.which("c++")):
        cli.error("--native needs Linux and c++ with C++17 support. Omit it for pure Python.")
    audit()
    audit_groups()
    audit_links()
    audit_repairs()
    audit_followup()
    run(CONDITIONAL, "check.py")
    audit_bounds()
    audit_latest()
    audit_depth()
    # Timings are retained as measured. Native mode also repeats the
    # deterministic stress, history and truth-table checks for Note 13.
    run(EXPERIMENTS.parent / "benchmarks" / "unified", "check.py",
        *(["--replay"] if args.native else []))
    # New experiments reuse the pinned source and inputs in this checkout.
    extra = ["--full"] if args.native else []
    run(EXPERIMENTS / "combined", "check.py", *extra)
    run(EXPERIMENTS, "check_frontier.py", *extra)
    if args.full:
        reproduce(args.native)
    else:
        run(DEPTH, "check.py")
        print("Saved results checked for all nineteen studies.", flush=True)
