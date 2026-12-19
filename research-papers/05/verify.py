"""Replay the four fixed finite checks accompanying LockLab Working Paper 05."""
import difflib
import os
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or later is required.")
    folder = Path(__file__).resolve().parent / "checks"
    with TemporaryDirectory(prefix="locklab05-") as tmp:
        binary = Path(tmp) / ("census.exe" if os.name == "nt" else "census")
        tasks = [("examples.py", "examples.txt"), ("verify.py", "expected.txt"),
                 ("face_census.py", "face_census.txt"), ("census.cpp", "census.txt")]
        for filename, reference in tasks:
            print("Checking", filename, flush=True)
            source = folder / filename
            if source.suffix == ".cpp":
                compiler = shlex.split(os.environ.get("CXX", "c++"))
                subprocess.run([*compiler, "-O3", "-std=c++20", str(source), "-o",
                                str(binary)], cwd=tmp, check=True)
                cmd = [str(binary)]
            else:
                cmd = [sys.executable, "-I", "-B", str(source)]
            output = subprocess.check_output(cmd, cwd=tmp, text=True, encoding="utf-8")
            expected = (folder / reference).read_text(encoding="utf-8")
            if output != expected or not output.endswith("PASS\n"):
                print("".join(difflib.unified_diff(expected.splitlines(True),
                      output.splitlines(True), fromfile=reference, tofile="rerun")))
                raise SystemExit("Unexpected verification output from " + filename)
            print("Matched", reference, flush=True)
    print("All four checks matched the published transcripts.")


if __name__ == "__main__":
    main()
