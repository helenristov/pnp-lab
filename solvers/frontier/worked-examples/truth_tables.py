"""Exhaustively validate the 14 README fixtures using only the standard library."""
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Recognizer name, README witness in variable order, exact SAT model count.
PAIRS = (
    ("two_sat", "11", 1),
    ("horn", "111", 1),
    ("dual_horn", "000", 1),
    ("renamable_horn", "0010", 2),
    ("binary_coverage", "110", 2),
    ("affine", "0001", 4),
    ("elimination", "000", 1),
)


def read_example(path):
    """Read these fixtures' DIMACS subset with one clause per line."""
    header, *lines = path.read_text(encoding="ascii").splitlines()
    p, kind, n, m = header.split()
    n, m = int(n), int(m)
    if (p, kind) != ("p", "cnf") or n not in (2, 3, 4) or len(lines) != m:
        raise ValueError(f"{path}: bad DIMACS header or clause count")
    clauses = []
    for i, line in enumerate(lines, 2):
        values = tuple(map(int, line.split()))
        if len(values) < 2 or values[-1] != 0 or any(
            not 1 <= abs(v) <= n for v in values[:-1]
        ):
            raise ValueError(f"{path}:{i}: invalid clause")
        clauses.append(values[:-1])
    return n, tuple(clauses)


def cases():
    for method, key, count in PAIRS:
        for status in ("SAT", "UNSAT"):
            name = f"{method}-{status.lower()}"
            n, rows = read_example(HERE / (name + ".dimacs"))
            models = set()
            for bits in product("01", repeat=n):
                true = {i if bit == "1" else -i for i, bit in enumerate(bits, 1)}
                if all(true.intersection(row) for row in rows):
                    models.add("".join(bits))
            expected = count if status == "SAT" else 0
            if len(models) != expected or (expected and key not in models):
                raise ValueError(f"{name}: unexpected models {models}")
            yield name, method, n, rows, models


if __name__ == "__main__":
    for name, _, n, rows, models in cases():
        print(f"{name}: {len(models)}/{2**n} models", *sorted(models))
    print("PASS: 14 truth tables")
