"""Shared DIMACS interface and baseline compatibility for the SCC solvers."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]

# These are the existing public counters, in their original order. Zero counts
# on 2-CNF describe the skipped search. Graph work has its own two_sat record.
FIELDS = (
    "nodes splits probes failed_trials common_units binary_clauses signed_links "
    "parity_equations initial_rank reductions algebra_units algebra_conflicts "
    "single_repairs block_repairs guarded_repairs proof_checks captured_keys "
    "separator_choices max_depth algebra_finished proof_splits flip_repairs "
    "overwrite_repairs"
).split()


def validate_wider(n, rows, limit):
    """Apply the original normalized input limits before optional rewriting."""
    if not 1 <= n <= limit or len(rows) > 100_000:
        raise ValueError(f"Wider inputs require 1 to {limit} variables and at most 100000 clauses")
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) > 3:
            raise ValueError("Expected a list or tuple of at most three literals")
        if any(type(x) is not int or not 1 <= abs(x) <= n for x in row):
            raise ValueError("Invalid literal")
        if len(set(map(abs, row))) != len(row):
            raise ValueError("Wider inputs require distinct variables in each clause")


def read_dimacs(path):
    """Read an explicit DIMACS formula in the source clause order."""
    n = count = None
    rows, row = [], []
    with path.open(encoding="ascii") as source:
        for line in source:
            fields = line.split()
            if not fields or fields[0] == "c":
                continue
            if fields[:2] == ["p", "cnf"]:
                if n is not None or len(fields) != 4:
                    raise ValueError("Expected one DIMACS header")
                n, count = map(int, fields[2:])
                continue
            if n is None:
                raise ValueError("Missing DIMACS header")
            for token in fields:
                x = int(token)
                if x:
                    row.append(x)
                else:
                    rows.append(tuple(row))
                    row = []
    if n is None or row or count != len(rows):
        raise ValueError("Missing header, clause terminator or wrong clause count")
    return n, rows


def main(name, solver):
    parser = argparse.ArgumentParser(description=f"{name} on a DIMACS CNF file")
    parser.add_argument("file", type=Path)
    parser.add_argument("--decision-only", action="store_true",
                        help="Decide 2-CNF without building a full assignment")
    parser.add_argument("--json", action="store_true",
                        help="Print the result as JSON, including available evidence")
    args = parser.parse_args()
    try:
        n, rows = read_dimacs(args.file)
        if args.decision_only:
            answer = {"status": solver.decide_2sat(n, rows)}
        else:
            answer = solver.solve(n, rows)
    except (ValueError, OSError, OverflowError, RuntimeError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(answer, indent=2))
    else:
        print("s", answer["status"] + "ISFIABLE")
        if answer.get("key") is not None:
            print("v", *(i if b == "1" else -i for i, b in enumerate(answer["key"], 1)), 0)
