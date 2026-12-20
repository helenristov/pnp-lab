"""Check that formulas containing triples retain the original solver behavior."""
import hashlib
import json
import random
from pathlib import Path

# Frozen outputs from the baseline at d0a599789878b8085b9a8573b3c15b550d3a9d47.
BASELINE = Path(__file__).resolve().parent / "records" / "wider-base.txt"


def sample():
    # Keep the random stream and row order identical to the baseline run.
    rng = random.Random(20261219)
    for _ in range(512):
        n = rng.randrange(3, 10)
        rows = []
        for _ in range(rng.randint(1, 3 * n)):
            width = rng.choice([1, 2, 3])
            rows.append(tuple(x * rng.choice([-1, 1])
                              for x in rng.sample(range(1, n + 1), width)))
        rows.insert(rng.randrange(len(rows) + 1), tuple(rng.sample(range(1, n + 1), 3)))
        yield n, rows


def fingerprint(engine):
    digest = hashlib.sha256()
    count = 0
    for n, rows in sample():
        answer = engine.solve(n, rows)
        assert "two_sat" not in answer
        for key in ("ns", "prep_ns", "pre_us", "search_us"):
            answer.pop(key, None)
        digest.update(json.dumps([n, rows, answer], sort_keys=True).encode())
        count += 1
    return count, digest.hexdigest()


def check(solvers):
    actual = []
    for label, engine in solvers.items():
        count, digest = fingerprint(engine)
        actual.append(f"{label} {count} {digest}")
    assert actual == BASELINE.read_text().splitlines(), actual
    print("All non-timing fields matched the original 512 wider runs per configuration.",
          flush=True)
