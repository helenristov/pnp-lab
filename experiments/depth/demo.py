"""Show three certificates for setting dial 1 on in the same 50-dial lock."""
from locks12 import ROOT, baseline, make
from parity_proof import discover, read_cnf, verify_proof
from separator import certify, proof


def main():
    n, formula = read_cnf(ROOT / "data/chain50.cnf")
    assert (n, formula) == make(16)[:2]
    print(f"{n} dials, {len(formula)} clauses. Try setting dial 1 to 1.")
    depth, nodes = baseline(16)
    assert (depth, nodes) == (16, 131071)
    print(f"Note 11 score     | {depth} splits on the longest path | {nodes:,} proof nodes")

    limited, _ = proof(n, formula, 1, 4)
    assert limited is None
    print("Balanced, cap 4   | UNKNOWN")
    trees, work = proof(n, formula, 1, 5)
    assert trees and certify(n, formula, 1, trees) == 5
    nodes = sum(len(trace) for _, trace in trees)
    assert nodes == 63
    print(f"Balanced, cap 5   | 5 splits on the longest path | {nodes} proof nodes")
    print(f"Discovery made {work['calls']} calls including work outside the final tree.")

    # Algebra receives only the clauses and dial count. It discovers the targets.
    rows, turns, conflict = discover(n, formula)
    assert conflict is None and set(turns) == {-1, 1}
    assert len(rows) == 32
    for target, certificate in turns.items():
        assert verify_proof(n, formula, rows, target, certificate)
        assert len(certificate) == 1 and certificate[0][1].bit_count() == len(rows)
    print(f"Parity proof      | 0 binary splits | {len(rows)} equations combined")
    print("The end dials disagree on every key. Either setting of dial 1 preserves every key.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    main()
