"""Run one normalized DIMACS instance with a frozen Note 35 configuration."""
import argparse
from pathlib import Path

from fast import Adapter, Fast, locklab
from candidate import candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", choices=["native", "native-plus"], required=True)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        n, rows = locklab.parse(args.input.read_text(encoding="ascii"))
        solver = candidate() if args.solver == "native-plus" else Fast(Adapter())
        result = solver.solve(n, rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print("s", result["status"] + "ISFIABLE")
    if result["key"] is not None:
        print("v", *(i if b == "1" else -i for i, b in enumerate(result["key"], 1)), 0)


if __name__ == "__main__":
    main()
