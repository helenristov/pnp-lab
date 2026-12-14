"""Validate the paired records, sample membership and every stored SAT key."""
from collections import Counter
import csv
import json

from experiment import CONFIG, RESULTS, ROOT, cases, digest


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def check():
    previous = read_csv(ROOT.parent / "hidden-links/results/trials.csv")
    old = {(int(row["n"]), int(row["id"])): row for row in previous
           if row["split_status"] == "UNKNOWN"}
    cohort = read_csv(ROOT / "cohort.csv")
    assert len(old) == len(cohort) == 250
    assert Counter(r["previous_limit5"] for r in cohort) == {"UNKNOWN": 220, "SAT": 30}
    assert {(int(r["n"]), int(r["id"])) for r in cohort} == old.keys()
    for row in cohort:
        source = old[int(row["n"]), int(row["id"])]
        assert row["sha256"] == source["sha256"]
        if row["previous_limit5"] == "SAT":
            assert int(source["solutions"]) > 0
    samples = read_csv(RESULTS / "audit.csv")
    assert len(samples) == 320 * len(CONFIG)
    audit = {(r["group"], int(r["n"]), int(r["id"]), r["mode"]): r for r in samples}
    assert len(audit) == len(samples)
    exact, decided, final, seen = Counter(), Counter(), Counter(), set()
    with (RESULTS / "runs.jsonl").open() as stream:
        for line, (group, seed, n, ident, rows) in zip(stream, cases(), strict=True):
            data = json.loads(line)
            signature = digest(rows)
            assert signature not in seen
            seen.add(signature)
            assert (data["group"], data["seed"], data["n"], data["id"], data["sha256"]) == (
                group, seed, n, ident, signature)
            total = int(audit[group, n, ident, "repair2"]["solutions"])
            if group == "selected":
                assert total == int(old[n, ident]["solutions"])
            exact[group, total > 0] += 1
            final[group, data["repair2"]["status"]] += 1
            for mode, (_, level, cap) in CONFIG.items():
                rec = audit.pop((group, n, ident, mode))
                run = data[mode]
                status, key = run["status"], run["key"]
                assert rec["status"] == status and rec["sha256"] == signature
                assert int(rec["solutions"]) == total
                assert int(rec["up_calls"]) == run["stats"]["up"]
                widths = [len(s["values"]) for s in run["trace"] if s["action"] == "repair"]
                assert len(widths) == int(rec["repairs"])
                assert max(widths, default=0) == int(rec["max_width"]) <= (cap or n)
                control = data[f"control{level}"]
                assert control["status"] == "UNKNOWN" or control == run
                assert status in ("SAT", "UNSAT", "UNKNOWN")
                decided[group, mode] += status != "UNKNOWN"
                if status == "SAT":
                    assert total > 0 and len(key) == n and set(key) <= {"0", "1"}
                    assert all(any((key[abs(x) - 1] == "1") == (x > 0) for x in c) for c in rows)
                else:
                    assert key is None and (status != "UNSAT" or total == 0)
    assert not audit and len(seen) == 320
    for group, truth, totals, outcomes in (
        ("selected", (202, 18), (0, 0, 69, 80, 141, 141, 146), (128, 18, 74)),
        ("fresh", (84, 16), (0, 0, 2, 5, 52, 53, 54), (42, 12, 46)),
    ):
        assert tuple(exact[group, b] for b in (True, False)) == truth
        assert tuple(decided[group, k] for k in CONFIG) == totals
        assert tuple(final[group, k] for k in ("SAT", "UNSAT", "UNKNOWN")) == outcomes
    print("Note 06 passed. Checked 320 inputs, 2,240 outcomes and every stored key.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    check()
