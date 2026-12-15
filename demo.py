"""Run one short example per Boolean Lock Lab study, or select a note by number."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent / "experiments"


def run(folder, script, *args):
    """Isolate the notes, which have different modules with the same names."""
    return subprocess.check_output([sys.executable, "-B", "-X", "utf8", script, *args],
                                   cwd=ROOT / folder, text=True, encoding="utf-8").strip()


def orientation():
    """Two locks with the same key"""
    for name in ("lab", "twin"):
        output = run("algebraic", "orientation.py", "--dimacs", f"results/{name}.cnf", "-k", "3")
        print(f"  {name}   {output.split()[0]}")
        for line in output.splitlines()[1:]:
            print("         " + line)


def algebra():
    """Raising the degree on the twin"""
    sys.path.insert(0, str(ROOT / "algebraic"))
    from algebraic_lock import read_cnf, solve, text_bits

    n, clauses = read_cnf(ROOT / "algebraic/results/twin.cnf")
    for degree in (3, 4):
        answer = solve(n, clauses, degree)
        key = f"   Key {text_bits(answer.key, n)}" if answer.key is not None else ""
        print(f"  Degree {degree}   {answer.status}   {answer.width} columns.{key}")


def probes():
    """One sign changes the answer"""
    for name in ("S", "U"):
        result = run("safe-dial", "probe.py", f"instances/{name}.cnf",
                     "--panel", "1", "2", "5", "--strict")
        trials = [line.split() for line in result.splitlines()]
        assert len(trials) == 8
        live = [row for row in trials if row[1] != "contradiction"]
        if not live:
            print(f"  {name}   UNSAT   All eight settings of dials 1, 2 and 5 contradict the rules.")
        else:
            for bits, status, key in live:
                assert status == "forced"
                print(f"  {name}   SAT     {bits} on dials 1, 2 and 5 forces {key}.")


def groups():
    """Finding a group in the 28-dial lock"""
    for cap in ("4", "5"):
        row = json.loads(run("safe-groups", "safe_groups.py", "instances/blocks28.cnf", "--cap", cap))
        print(f"  Limit {cap}   {row['status']}   {len(row['steps'])} moves,"
              f" {row['clauses_remaining']} clauses left.")


def links():
    """Recovering a six-dial ring"""
    row = json.loads(run("hidden-links", "links.py", "instances/equal6.cnf"))
    print(f"  {row['pairs']} linked pairs in {row['rounds']} sweep. Verified key {row['key']}.")


def repair():
    """A safe choice and a limit"""
    for name in ("case24-100", "three"):
        row = json.loads(run("branch-repair", "solver.py", f"examples/{name}.cnf"))
        change = next((s for s in row["trace"] if s["action"] == "repair"), None)
        if change:
            seed = change["seed"]
            print(f"  Setting dial {abs(seed)} to {int(seed > 0)} fixes a block of"
                  f" {len(change['values'])} dials.")
        print(f"  {name}   {row['status']}   {row['key'] or 'No certified next step.'}")


def followup():
    """The 64-dial result and the five-dial counterexample"""
    print("  " + run("proof-gaps", "demonstrate.py").replace("\n", "\n  "))


def conditional():
    """A safe turn on 18 dials and an eight-row certificate on 27"""
    output = run("conditional-repairs", "demo.py").replace(
        "python audit_masks.py", "python experiments/conditional-repairs/audit_masks.py")
    print("  " + output.replace("\n", "\n  "))
    print("  " + run("conditional-repairs", "verify27.py").replace("\n", "\n  "))


def adaptive():
    """Choosing the second question from the first answer"""
    print("  " + run("safe-turns", "demo.py").replace("\n", "\n  "))


def compact():
    """One repair for all six working keys of the four-dial lock"""
    print("  " + run("compact-repairs", "example.py").replace("\n", "\n  "))


def one_dial():
    """Prove two one-dial repairs using only the clauses"""
    for name in ("prior-001", "additional-027"):
        print("  " + run("one-dial", "example.py", name).replace("\n", "\n  "))


def depth():
    """Compare three proofs on the same 50-dial lock"""
    print("  " + run("depth", "demo.py").replace("\n", "\n  "))


def unified():
    """Check all 32 keys and compress a 69-dial lock to its five-dial core"""
    print("  " + run("../benchmarks/unified", "check.py", "--demo").replace("\n", "\n  "))


if __name__ == "__main__":
    demos = (orientation, algebra, probes, groups, links, repair, followup, conditional, adaptive,
             compact, one_dial, depth, unified)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("note", type=int, choices=range(1, len(demos)+1), nargs="?",
                     help="Optional study number. Omit to run all studies.")
    args = cli.parse_args()
    if not __debug__:
        cli.error("Run without -O to keep all checks enabled.")
    print("SAT means a verified key. UNSAT means no key. UNKNOWN means the test stalled.")
    for i, demo in enumerate(demos, 1):
        if args.note is None or args.note == i:
            print(f"\n{i:02}  {demo.__doc__}", flush=True)
            demo()
