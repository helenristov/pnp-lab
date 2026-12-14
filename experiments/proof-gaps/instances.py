"""Read the fixed, label-free selection. Signed integers are true literals."""
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "results"
DATA = BASE / "inputs/stalls.jsonl"
EXPECTED = "1df8f52daea2531a851873b2601d919149dc747eb4f3c742704357fa63581320"
DEPTHS = (0, 1, 2, 3, 4, 6)


def inputs():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == EXPECTED
    with DATA.open(encoding="ascii") as fp:
        for line in fp:
            item = json.loads(line)
            rows = list(map(tuple, item.pop("clauses")))
            assert hashlib.sha256(repr(rows).encode("ascii")).hexdigest() == item["sha256"]
            item["rows"] = rows
            yield item


def uid(case):
    return f"{case['group']}-{case['n']}-{case['id']}"


def residual(case):
    f = case["rows"]
    for step in case["prefix"]:
        f = simplify(f, set(step))
    return f


def simplify(f, w):
    return [tuple(t for t in c if -t not in w) for c in f if w.isdisjoint(c)]


def check_key(key, f):
    return all(any((key[abs(t)-1] == '1') == (t > 0) for t in c) for c in f)
