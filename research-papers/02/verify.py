"""Run the full Projective 3-SAT verification suite. Python 3.10+."""
from difflib import unified_diff
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
SUITE = [
    ("audit.py", "audit"),
    ("check_examples.py", "examples"),
    ("check_layout.py", "layout"),
    ("check_blocks.py", "blocks"),
    ("check_equality.py", "equality"),
    ("check_one_clause.py", "one-clause"),
    ("check_capacity.py", "capacity"),
    ("check_mixed.py", "mixed"),
]


def main():
    if sys.version_info < (3, 10) or not __debug__:
        raise SystemExit("Use Python 3.10 or later with assertions enabled.")
    for script, tag in SUITE:
        path = HERE / "expected" / (tag + ".txt")
        reference = path.read_text(encoding="utf-8")
        print("\n---", script, "---", flush=True)
        result = subprocess.run(
            [sys.executable, "-B", "-E", "-s", script],
            cwd=HERE, stdout=subprocess.PIPE, text=True, encoding="utf-8"
        )
        print(result.stdout, end="", flush=True)
        if result.returncode:
            raise SystemExit(f"{script} failed with exit status {result.returncode}")
        if reference != result.stdout:
            diff = unified_diff(reference.splitlines(True), result.stdout.splitlines(True),
                                fromfile="expected/" + path.name, tofile=script)
            sys.stderr.writelines(diff)
            raise SystemExit("Reference output mismatch.")
    print("\nAll", len(SUITE), "verification programs matched the recorded output.")


if __name__ == "__main__":
    main()
