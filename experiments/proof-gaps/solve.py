"""Run Note 07 on a saved stopping point or a DIMACS file with up to 64 dials."""
import argparse
import json
from pathlib import Path
import sys

from instances import inputs, uid, check_key
from pair_search import try_pairs
from probe import resume


def load_cnf(path):
    # Share Note 06's DIMACS parser and normalization checks.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "branch-repair"))
    from solver import read

    n, rows = read(path)
    if n > 64:
        raise ValueError("Note 07 supports at most 64 variables.")
    return dict(n=n, rows=rows, prefix=[])


def solve(case, direct=False):
    """Return the key, decisions and cost without consulting the saved answers."""
    if direct:
        # There can be no more than n splits along any path.
        result = resume(case, "direct", case["n"])
        assert result["status"] != "UNKNOWN"
        return dict(method="direct", status=result["status"], key=result["key"],
                    p2_calls=result["calls"])

    repair = resume(case, "repair", 2)
    result = dict(method="repairs_then_pairs", status=repair["status"], key=repair["key"],
                  p2_calls=repair["calls"], committed=[s[2] for s in repair["trace"] if s[2]],
                  pair_trials=0, final_pair=None)
    if repair["status"] == "UNKNOWN":
        remaining = dict(case, prefix=case["prefix"] + result["committed"])
        pair = try_pairs(remaining)
        result.update(status=pair["status"], key=pair["key"], pair_trials=pair["trials"],
                      final_pair=pair["seeds"], p2_calls=repair["calls"] + pair["trials"])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    choice = cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("--case", help="Resume a recorded ID, e.g. selected-64-65.")
    choice.add_argument("--cnf", type=Path, help="Start at the beginning of a DIMACS formula.")
    cli.add_argument("--direct", action="store_true", help="Use complete depth-first search instead.")
    args = cli.parse_args()
    if not __debug__:
        cli.error("Enable assertions by running without -O.")
    if args.case:
        case = next((c for c in inputs() if uid(c) == args.case), None)
        if case is None:
            cli.error("Unknown case. Choose an ID from results/ledger.csv.")
    else:
        try:
            case = load_cnf(args.cnf)
        except (ValueError, OSError) as exc:
            cli.error(str(exc))
    result = solve(case, args.direct)
    if result["status"] == "SAT":
        assert len(result["key"]) == case["n"] and check_key(result["key"], case["rows"])
    print(json.dumps(dict(source=args.case or str(args.cnf), dials=case["n"],
                          clauses=len(case["rows"]), prior_steps=len(case["prefix"]),
                          **result), indent=2))


if __name__ == "__main__":
    main()
