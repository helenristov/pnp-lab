"""Replay small Paper 06 test traces using exhaustive truth tables (Python 3.10+).

Run: python3 second.py traces.json
The first character is x1. A star in a state matches either bit. Image counts
count one check per discarded model and event, even if several images coincide.
No implementation, generated code or solver-reported model count is imported.
"""
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def fits(word, state):
    return all(s == "*" or w == s for w, s in zip(word, state, strict=True))


def apply_leaf(word, leaf):
    out = list(word)
    for j, index in enumerate(leaf["change"]):
        i = index - 1
        if leaf["kind"] == "flip":
            out[i] = "1" if word[i] == "0" else "0"
        else:
            out[i] = leaf["values"][j]
    return "".join(out)


def audit(run):
    n = run["n"]
    check(type(n) is int and 1 <= n <= 12, "outside the small test scope")

    def index(i):
        return type(i) is int and 1 <= i <= n

    def pattern(s):
        return isinstance(s, str) and len(s) == n and set(s) <= set("01*")

    rows = run["clauses"]
    check(isinstance(rows, list), "missing clauses")
    for row in rows:
        check(isinstance(row, list) and len(row) <= 3, "unexpected clause")
        check(all(type(x) is int and index(abs(x)) for x in row), "invalid literal")
        check(len(set(map(abs, row))) == len(row), "repeated clause variable")

    # Each assignment is the set of signed literals true under that assignment.
    models = set()
    for bits in product("01", repeat=n):
        true = {i if bit == "1" else -i for i, bit in enumerate(bits, 1)}
        if all(true.intersection(row) for row in rows):
            models.add("".join(bits))
    check(run["status"] == ("SAT" if models else "UNSAT"), "wrong status")
    check(run["key"] in models if models else run["key"] is None, "wrong key")

    totals = Counter(runs=1)
    live = models
    check(isinstance(run["attempts"], list), "expected a list of attempts")
    for step, a in enumerate(run["attempts"], 1):
        prefix = f"attempt {step}: "
        before, after = a["before"], a["after"]
        target, value = a["target"], a["value"]
        check(pattern(before), prefix + "invalid pre-state")
        check(index(target) and before[target-1] == "*", prefix + "target is not free")
        check(type(value) is int and value in (0, 1), prefix + "invalid target value")
        check({w for w in models if fits(w, before)} == live, prefix + "pre-state drift")
        outcome = a["outcome"]
        check(outcome in ("accepted", "declined", "witness"), prefix + "bad outcome")
        totals[outcome] += 1
        if outcome != "accepted":
            check(after in (None, before), prefix + "unaccepted repair committed")
            if outcome == "witness":
                check(run["key"] in live, prefix + "witness is not a live model")
            continue

        check(pattern(after) and fits(after, before), prefix + "lost a commitment")
        check(after[target-1] == str(value), prefix + "wrong committed target")
        kept = {w for w in models if fits(w, after)}
        expected = {w for w in live if w[target-1] == str(value)}
        check(kept == expected, prefix + "wrong retained model set")
        check(bool(kept) == bool(live), prefix + "satisfiability changed")

        leaves = a["leaves"]
        check(isinstance(leaves, list), prefix + "bad leaves")
        if a["kind"] != "guarded":
            check(len(leaves) == 1 and leaves[0]["kind"] == a["kind"],
                  prefix + "wrong unguarded leaf")
        for leaf in leaves:
            kind, change, values = leaf["kind"], leaf["change"], leaf["values"]
            check(pattern(leaf["domain"]), prefix + "bad leaf domain")
            check(kind in ("single", "overwrite", "flip"), prefix + "bad leaf kind")
            check(isinstance(change, list) and all(map(index, change))
                  and len(set(change)) == len(change) and target in change,
                  prefix + "bad change indices")
            if kind == "single":
                check(change == [target], prefix + "bad single repair")
            check(isinstance(values, str) and set(values) <= set("01")
                  and len(values) == (0 if kind == "flip" else len(change)),
                  prefix + "bad change values")

        dropped = live - kept
        totals["removed"] += len(dropped)
        totals["nonvacuous"] += bool(dropped)
        for word in sorted(dropped):
            matching = [leaf for leaf in leaves if fits(word, leaf["domain"])]
            check(len(matching) == 1, prefix + f"{word} has {len(matching)} leaves")
            image = apply_leaf(word, matching[0])
            check(image in kept, prefix + f"{word} -> {image} is not a retained model")
            totals["verified_images"] += 1
        live = kept
    check(not live or run["key"] in live, "key violates final commitments")
    return totals


def main(path):
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    check(isinstance(records, list) and records, "expected nonempty trace list")
    totals = Counter()
    for i, run in enumerate(records, 1):
        try:
            totals.update(audit(run))
        except (ValueError, TypeError, KeyError, IndexError) as error:
            raise SystemExit(f"FAIL record {i} ({run.get('engine')}, {run.get('id')}): {error}") from error
    fields = ("runs", "accepted", "declined", "witness", "nonvacuous", "removed", "verified_images")
    print("Independent replay PASS", *(f"{k}={totals[k]}" for k in fields))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 second.py traces.json")
    main(sys.argv[1])
