"""Reconstruct the 220 prior misses from Note 05. Run after Hidden Links trials."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from bounded import overwrite_bits, passes, reduce_by_repairs, replay

ROOT = Path(__file__).resolve().parent
LINKS = ROOT.parent / "hidden-links"
sys.path.insert(0, str(LINKS))
from condition import split
from design import samples


def screen(n, rows):
    steps, rest = reduce_by_repairs(rows, 5)
    assert replay(rows, steps, 5) == rest
    goals = [(goal,) for goal, _ in steps]
    if not rest:
        key = overwrite_bits("0" * n, [goal for goal, _ in steps])
        source = "repair"
    elif steps:
        # Keep only the goals. A proof's other bits are never mandatory here.
        result = split(n, rows + goals, depth=1)
        if result["status"] != "SAT":
            assert result["status"] == "UNKNOWN"
            return "unresolved"
        key = result["key"]
        source = "combined"
    else:
        return "unresolved"  # Exactly the original, already undecided input.
    assert len(key) == n and passes(key, rows) and passes(key, goals)
    return source


def main():
    with (LINKS / "results/trials.csv").open(newline="") as stream:
        previous = list(csv.DictReader(stream))
    counts = Counter()
    derived = []
    for old, (seed, n, ident, rows) in zip(previous, samples(), strict=True):
        digest = sha256(repr(rows).encode("ascii")).hexdigest()
        assert (old["seed"], old["n"], old["id"], old["sha256"]) == (
            str(seed), str(n), str(ident), digest)
        if old["split_status"] != "UNKNOWN":
            continue
        source = screen(n, rows)
        counts[source] += 1
        status = "UNKNOWN" if source == "unresolved" else "SAT"
        derived.append([str(n), str(ident), digest, status])
    with (ROOT / "cohort.csv").open(newline="") as stream:
        header, *expected = csv.reader(stream)
    assert header == ["n", "id", "sha256", "previous_limit5"]
    assert derived == expected
    assert counts == {"repair": 23, "combined": 7, "unresolved": 220}
    print("Matched all 250 prior cases. 23 keys from repairs, 7 more with a split, 220 unresolved.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    main()
