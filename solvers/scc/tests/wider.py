"""Check certified dispatch, truth tables and unchanged fallback behavior."""
import hashlib
import json
import random
from collections import Counter
from itertools import combinations, product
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


def truth_table(n, rows):
    """Independent oracle on the frozen samples with at most nine variables."""
    assert n <= 9
    triples = [frozenset(row) for row in rows if len(row) == 3]
    candidate = {frozenset(row) for row in rows if len(row) <= 2}
    for left, right in combinations(triples, 2):
        pair = left & right
        # The remaining two literals must be opposites.
        if len(pair) == 2 and sum(left ^ right) == 0:
            candidate.add(pair)

    def models(formula):
        return {"".join(word) for word in product("01", repeat=n)
                if all(any((word[abs(x)-1] == "1") == (x > 0) for x in row)
                       for row in formula)}

    original, binary = models(rows), models(candidate)
    assert original <= binary
    direct = all(any(len(pair) == 2 and pair <= triple for pair in candidate)
                 for triple in triples)
    if direct:
        assert original == binary
        return original, "direct"
    return original, "implication" if original == binary else "fallback"


def stable(answer):
    return {k: v for k, v in answer.items() if k not in ("ns", "prep_ns", "pre_us", "search_us")}


def check(solvers):
    # Direct calls pin the archived outputs even when certification now succeeds.
    from solvers.scc.unified_scc import _original_unified
    from solvers.scc.native_scc import _original_native

    cases = [(n, rows, *truth_table(n, rows)) for n, rows in sample()]
    counts = Counter(route for _, _, _, route in cases)
    assert counts == {"direct": 49, "implication": 280, "fallback": 183}, counts
    actual = []
    for label, engine in solvers.items():
        base = _original_unified() if label == "Unified" else _original_native(label == "Rewrite")
        digest = hashlib.sha256()
        for i, (n, rows, models, route) in enumerate(cases, 1):
            before = stable(base.solve(n, list(rows)))
            digest.update(json.dumps([n, rows, before], sort_keys=True).encode())
            result = engine.solve(n, list(rows))
            expected = "SAT" if models else "UNSAT"
            assert result["status"] == before["status"] == expected, (label, i)
            for answer in (result, before):
                if models:
                    assert answer["key"] in models, (label, i)
                else:
                    assert answer["key"] is None
            if route == "fallback":
                assert stable(result) == before, (label, i)
                try:
                    engine.decide_certified(n, rows)
                except ValueError:
                    continue
                raise AssertionError((label, i, "uncertified decision"))
            else:
                assert "two_sat" in result and result["coverage"]["method"] == route, (label, i)
                work = result.get("work", result)
                assert work["nodes"] == work["splits"] == work["probes"] == 0
                assert engine.decide_certified(n, rows) == expected, (label, i)
        actual.append(f"{label} {len(cases)} {digest.hexdigest()}")
    assert actual == BASELINE.read_text().splitlines(), actual
    print("512 wider decisions per configuration matched truth tables and the original engines. "
          "49 direct, 280 implication, 183 fallback. All non-timing fallback fields and "
          "original fingerprints matched.", flush=True)
