"""Reproduce the small correctness checks for LockLab working paper 03."""
import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
COMMIT = "ed2a99bb36a6c4acde42eabecb58add5ecf6db9e"


def cases():
    """A fixed test set in the normalized signed-literal format."""
    chain = [(1,), (-1, 2), (-2, 3), (-3, 4)]
    triangle = [(1, 2), (-1, -2), (2, 3), (-2, -3), (3, 1), (-3, -1)]
    square = triangle[:4] + [(3, 4), (-3, -4), (4, 1), (-4, -1)]
    signs = list(product((1, -1), (2, -2), (3, -3)))
    # x1 + x2 + x3 = 0 and x1 + x2 + x4 = 1 over F2.
    parity = [(-1, 2, 3), (1, -2, 3), (1, 2, -3), (-1, -2, -3),
              (1, 2, 4), (-1, -2, 4), (-1, 2, -4), (1, -2, -4)]
    # Each pair of clauses with opposite signs on the padding variable
    # is equivalent to its two-literal prefix.
    first = [(3, -5, 1), (3, -5, -1), (-3, 5, 1), (-3, 5, -1)]
    same = [(4, -5, 2), (4, -5, -2), (-4, 5, 2), (-4, 5, -2)]
    opposite = [(4, 5, 2), (4, 5, -2), (-4, -5, 2), (-4, -5, -2)]
    return [
        ("empty-formula", 2, [], 4),
        ("empty-clause", 2, [()], 0),
        ("signed-triple", 3, [(1, -2, 3)], 7),
        ("opposite-units", 1, [(1,), (-1,)], 0),
        ("unit-chain", 4, chain, 1),
        ("closed-chain", 4, chain + [(-4,)], 0),
        ("square", 4, square, 2),
        ("triangle", 3, triangle, 0),
        ("seven-signs", 3, signs[:7], 1),
        ("eight-signs", 3, signs, 0),
        ("opposite-link", 5, parity + first + opposite, 4),
        ("same-link", 5, parity + first + same, 0),
    ]


def truth_table(n, rows):
    return {"".join(bits) for bits in product("01", repeat=n)
            if all(any((bits[abs(x)-1] == "1") == (x > 0) for x in c)
                   for c in rows)}


def stage(repo, target):
    """Copy only the required, pinned files into an isolated temporary tree."""
    entries = (HERE/"sources.sha256").read_text(encoding="ascii").splitlines()
    assert len(entries) == 16
    for entry in entries:
        checksum, name = entry.split()
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(name)
        source = (repo/relative).read_bytes().replace(b"\r\n", b"\n")
        if sha256(source).hexdigest() != checksum:
            raise ValueError(f"{name} differs from the file at {COMMIT}")
        out = target/relative
        out.parent.mkdir(exist_ok=True, parents=True)
        out.write_bytes(source)


def configurations(target):
    # Load each historical wrapper by file name to keep its global state separate.
    for path, label, args in [
        ("unified", "Unified (original)", ()),
        ("unified-256", "Unified-256 Improved", ("improved",)),
    ]:
        spec = spec_from_file_location("paper3_" + path.replace("-", "_"),
                                       target/"benchmarks"/path/"locklab.py")
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        yield label, module.Solver(*args)
    sys.path.insert(0, str(target/"solvers"))
    from fast import Adapter, Fast
    from candidate import candidate
    yield "Native", Fast(Adapter())
    yield "Native+", candidate()


def run(label, solver, tests):
    models = unsat = 0
    demonstration = []
    for name, n, rows, accepted in tests:
        original = tuple(rows)
        result = solver.solve(n, list(original))
        key = result["key"]
        if accepted:
            assert result["status"] == "SAT" and key in accepted, (label, name, key)
            # An independent check directly evaluates the original literal signs.
            signed = {i if b == "1" else -i for i,b in enumerate(key, 1)}
            assert all(signed.intersection(c) for c in original), (label, name)
            models += 1
        else:
            assert result["status"] == "UNSAT" and key is None, (label, name)
            unsat += 1
        if name in ("same-link", "opposite-link"):
            work = result.get("work", result)
            counters = tuple(work[k] for k in (
                "parity_equations", "binary_clauses", "signed_links",
                "algebra_finished", "algebra_conflicts", "splits"))
            assert counters == (2, 4, 2, 1, int(not accepted), 0), (label, name, counters)
            demonstration.append((name, counters))
    assert (models, unsat) == (6, 6)
    print(label, "6 models validated, 6 UNSAT results confirmed")
    for name, counters in demonstration:
        print(" ", name, *counters)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo", type=Path, help="trusted pnp-lab checkout root")
    group.add_argument("--truth-only", action="store_true", help="skip solver execution")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run Python without -O or -OO.")
    sys.dont_write_bytecode = True
    tests = []
    print("case variables clauses assignments models")
    for name, n, rows, expected in cases():
        accepted = truth_table(n, rows)
        assert len(accepted) == expected, name
        tests.append((name, n, rows, accepted))
        print(name, n, len(rows), 1 << n, len(accepted))
    assert len(tests) == 12 and sum(1 << n for _,n,_,_ in tests) == 154
    if args.truth_only:
        print("Truth tables only. No solver was tested.")
        return
    print("Required source revision", COMMIT)
    print("Counters: parity_equations binary_clauses signed_links algebra_finished algebra_conflicts splits")
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        stage(args.repo.resolve(), target)
        for label, solver in configurations(target):
            run(label, solver, tests)
    print("PASS: 48 solver results, 24 checked models, 24 verified UNSAT decisions")


if __name__ == "__main__":
    main()
