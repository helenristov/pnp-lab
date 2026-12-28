"""Run every worked example through both the named method and Frontier."""
import argparse
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run without -O or -OO. Frontier's checker requires assertions.")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check
import pipeline
import recognizers
from truth_tables import cases


def direct_answer(method, n, rows):
    result = getattr(recognizers, method)(n, list(rows))
    if result is None:
        raise ValueError(f"{method} declined its worked example")
    if result[0] == "SAT":
        bits = "".join("1" if result[1][v] else "0" for v in range(1, n + 1))
        return {"status": "SAT", "key": bits}
    status, proof, extra = result
    return {"status": status, "proof": proof, **(extra or {})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="print keys and proofs as JSON")
    args = parser.parse_args()
    checked = 0
    for name, method, n, rows, models in cases():
        expected = "SAT" if models else "UNSAT"
        answers = {
            "direct": direct_answer(method, n, rows),
            "pipeline": pipeline.solve(n, list(rows)),
        }
        for route, answer in answers.items():
            if answer["status"] != expected:
                raise ValueError(f"{name} {route}: expected {expected}, got {answer}")
            if models and answer["key"] not in models:
                raise ValueError(f"{name} {route}: invalid model")
            check.check(n, rows, answer)
            checked += 1
            if args.show:
                evidence = {k: answer[k] for k in ("status", "key", "proof", "xor") if k in answer}
                print(name, route, json.dumps(evidence, sort_keys=True))
        print(f"PASS {name}: model count {len(models)}, both certificates checked")
    if checked != 28:
        raise RuntimeError(f"Expected 28 certificate checks, got {checked}")
    print("PASS: 14 examples, 28 certificate checks")


if __name__ == "__main__":
    main()
