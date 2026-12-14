"""Find the adaptive rule first, then audit the result against the old keys."""
import json
from pathlib import Path

from discover import discover, verify
from previous import keys_for_grids, verify as verify_keys
from safe_turn import family, find_rule, load_dimacs

HERE = Path(__file__).resolve().parent


def record(name):
    return json.loads((HERE / "data" / (name + ".json")).read_text(encoding="utf-8"))


def main():
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    runs = record("replay")
    for label, n, depth in (("challenge", 18, 1), ("barrier", 27, 2)):
        formula = load_dimacs(HERE / "inputs" / (label + ".cnf"))
        result = discover(formula, depth)
        assert result is not None
        result["clause_checks"] = verify(formula, result)
        assert result["clause_checks"] is not None
        assert result == record(f"discovered{n}")

        # Audit only after discovery. A repair acts on hypothetical keys.
        keys = keys_for_grids(formula, n)
        target, tree = result["target"], result["tree"]
        reads = verify_keys(keys, target, tree)
        kept = sum(bool(x & (1 << (abs(target) - 1))) == (target > 0) for x in keys)
        row = runs[label]
        assert (len(keys), kept, reads) == (row["input_keys"], row["surviving"], row["total_reads"])
        print(f"{n} dials. Set dial {abs(target)} to {int(target > 0)}. "
              f"{kept:,} of {len(keys):,} keys remain.")
        if n == 27:
            print(f"Read dial {tree['read']}. A 0 selects dial {tree['zero']['read']}, "
                  f"a 1 selects dial {tree['one']['read']}.")
            print(f"Two readings per repair. Finding the rule took {result['distinct_probes']} "
                  f"distinct propagation tests. Verified {result['clause_checks']} clause cases.")

    rule = find_rule(family(20))
    assert rule and rule.switch == 1 and len(rule.links) == 20 and len(rule.readings()) == 40
    print("101-dial construction. The rule reads 40 inputs and uses 20 XOR comparisons.")
    controls = runs["controls"]
    assert controls == {"inputs": 100, "parity_hits": 0, "selector_hits": 0}
    print("Saved control result. Neither detector certified a first turn on the 100 earlier 64-dial formulas.")


if __name__ == "__main__":
    main()
