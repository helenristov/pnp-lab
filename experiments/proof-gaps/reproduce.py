"""Run every study stage in a new directory. Compare with the delivered records."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--native", action="store_true", help="Build fast.cpp with a C++17 compiler on Linux.")
    args = cli.parse_args()
    if not __debug__ or args.workers < 1:
        raise SystemExit("Use a positive worker count and enable assertions.")
    with TemporaryDirectory(prefix="proof-gaps-") as workspace:
        folder = Path(workspace)
        for src in HERE.glob("*.py"):
            shutil.copy2(src,folder)
        shutil.copytree(HERE / "inputs", folder / "inputs")
        if args.native:
            subprocess.run(["c++", "-std=c++17", "-O3", "-shared", "-fPIC",
                            str(HERE / "fast.cpp"), "-o", str(folder / "fast.so")],check=True)
        def run(*a,**kwargs):
            subprocess.run([sys.executable, "-B", *a], check=True, cwd=folder, **kwargs)
        run("tests.py")
        run("family.py")
        for step in ("probe", "pair_search", "exact", "examine", "controls", "pairs"):
            print("Recomputing", step, flush=True)
            run(step+".py", "--workers",str(args.workers))
        with (folder / "results/summary.txt").open("w", encoding="utf-8") as fp:
            run("report.py",stdout=fp)
        run("verify_keys.py")
        def files(d):
            return {f.name: f.read_text(encoding="utf-8") for f in (d / "results").iterdir() if f.is_file()}
        saved, fresh = files(HERE), files(folder)
        assert saved.keys()==fresh.keys(), saved.keys() ^ fresh.keys()
        for k in saved:
            assert saved[k] == fresh[k], k
        print("All",len(saved),"result files match.")
