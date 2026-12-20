"""Shared DIMACS interface and baseline compatibility for the SCC solvers."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]

# These are the existing public counters, in their original order. Zero counts
# on SCC inputs describe the skipped search. Graph work has its own two_sat record.
FIELDS = (
    "nodes splits probes failed_trials common_units binary_clauses signed_links "
    "parity_equations initial_rank reductions algebra_units algebra_conflicts "
    "single_repairs block_repairs guarded_repairs proof_checks captured_keys "
    "separator_choices max_depth algebra_finished proof_splits flip_repairs "
    "overwrite_repairs"
).split()


def validate_fallback(n, rows, limit):
    """Row validity was checked before certification. Only CPU engine caps remain."""
    if not 1 <= n <= limit or len(rows) > 100_000:
        raise ValueError(f"Uncertified inputs require 1 to {limit} variables and at most 100000 clauses")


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


def main(name, solver_type):
    parser = argparse.ArgumentParser(description=f"{name} on a DIMACS CNF file")
    parser.add_argument("file", type=Path)
    parser.add_argument("--backend", choices=("auto", "python", "cpp"), default="auto",
                        help="Binary certification backend. Auto uses a local C++ build when available.")
    parser.add_argument("--decision-only", action="store_true",
                        help="Decide 2-CNF or certified triples without search or a full assignment")
    parser.add_argument("--json", action="store_true",
                        help="Print the result as JSON, including available evidence")
    args = parser.parse_args()
    try:
        solver = solver_type(backend=args.backend)
        n, rows = read_dimacs(args.file)
        if args.decision_only:
            answer = {"status": solver.decide_certified(n, rows)}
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
