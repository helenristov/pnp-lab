"""Deterministic, incomplete SAT simplifier for normalized CNF of width at most 3.

Signed integers encode literals. A positive number sets a variable to 1.
A propagation call returns a set of literals, or None for a proved conflict.
The solver has no dependencies on the test corpus or the exact auditor.
"""
import argparse
import json
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path


def check_input(n, rows):
    if n < 0 or any(len(c) > 3 or len(c) != len(set(map(abs, c))) or
                    any(not 1 <= abs(x) <= n for x in c) for c in rows):
        raise ValueError("Use 0 to 3 distinct variables per clause with IDs from 1 to n.")


def read(path):
    rows, buffer, header = [], [], None
    for line in Path(path).read_text(encoding="ascii").splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[:2] == ["p", "cnf"]:
            if header is not None or len(fields) != 4:
                raise ValueError("One DIMACS header required.")
            header = tuple(map(int, fields[2:]))
            continue
        for x in map(int, fields):
            if x:
                buffer.append(x)
            else:
                rows.append(tuple(buffer))
                buffer = []
    if header is None or buffer or header[1] != len(rows):
        raise ValueError("Check the DIMACS header and clause terminators.")
    check_input(header[0], rows)
    return header[0], rows


def restrict(rows, chosen):
    """Delete satisfied clauses and false literals."""
    return [tuple(x for x in c if -x not in chosen)
            for c in rows if chosen.isdisjoint(c)]


def passed(rows, key):
    return all(any((key[abs(x) - 1] == "1") == (x > 0) for x in c) for c in rows)


class Engine:
    def __init__(self, rows, stats):
        self.stats = stats
        self.rows = rows
        self.vs = sorted(set(abs(x) for c in rows for x in c))
        self.units = [c[0] for c in rows if len(c) == 1]
        self.empty = () in rows
        self.watch = defaultdict(list)
        for c in rows:
            if len(c) >= 2:
                for x in c:
                    # If x becomes false, we need at least one remaining literal.
                    # For binaries the sole remaining literal is stored twice.
                    tail = [y for y in c if x != y]
                    self.watch[-x].append((tail[0], tail[-1]))

    def up(self, base, assumptions):
        """Propagate additions to a closed base. For a fresh call include units."""
        self.stats["up"] += 1
        if self.empty:
            return None
        known = base.copy()
        todo = list(assumptions)
        while todo:
            x = todo.pop()
            if x in known:
                continue
            if -x in known:
                return None
            known.add(x)
            for a, b in self.watch[x]:
                if a == b or -a in known:
                    todo.append(b)
                elif -b in known:
                    todo.append(a)
        return known

    def close(self, assumptions=(), level=2):
        """P1 is unit propagation. P2 also eliminates failed literals to closure."""
        self.stats["close"] += 1
        base = self.up(set(), chain(self.units, assumptions))
        if base is None or level == 1:
            return base
        while True:
            for i in self.vs:
                if i in base or -i in base:
                    continue
                if self.up(base, (-i,)) is None:
                    base = self.up(base, (i,))
                    break
                if self.up(base, (i,)) is None:
                    base = self.up(base, (-i,))
                    break
            else:
                return base
            if base is None:
                return None

    def certifies(self, goal, w, level, direct_only=False):
        """Check all shortened clauses under the opposite seed, before any edits."""
        self.stats["candidates"] += 1
        for c in self.rows:
            if not w.isdisjoint(c):
                continue
            d = tuple(x for x in c if -x not in w)
            if len(d) == len(c):
                continue
            if direct_only:  # Autarkies must directly satisfy every touched clause.
                return False
            self.stats["checks"] += 1
            if self.close([-goal] + [-x for x in d], level) is not None:
                return False
        return True


def solve(n, rows, mode="repair", level=2, cap=None):
    """The optional cap restricts only the final repair phase in each round."""
    rows = [tuple(c) for c in rows]
    check_input(n, rows)
    if mode not in ("repair", "control", "autarky") or level not in (1, 2):
        raise ValueError("Bad mode or propagation level.")
    if cap is not None and cap < 1:
        raise ValueError("The repair width must be positive.")
    original = rows
    chosen = set()
    history = []
    stats = Counter()

    def finish(status):
        key = None
        if status == "SAT":
            key = "".join("1" if i in chosen else "0" for i in range(1, n + 1))
            if not passed(original, key):
                raise AssertionError("Key failed")
        return dict(status=status, key=key, trace=history, stats=dict(stats))

    def commit(reason, seed, w):
        nonlocal rows
        history.append(dict(action=reason, seed=seed, values=sorted(w, key=abs)))
        chosen.update(w)
        rows = restrict(rows, w)

    while rows:
        engine = Engine(rows, stats)
        forced = engine.close(level=level)
        if forced is None:
            history.append(dict(action="conflict", seed=None, values=[]))
            return finish("UNSAT")
        if forced:
            commit("forced", None, forced)
            continue

        # First scan. Either commit a proved fact or key, or retain all proposals.
        options = []
        for lit in (t for i in engine.vs for t in (-i, i)):
            w = engine.close([lit], level)
            if w is None:
                commit("refuted", lit, {-lit})
                break
            if all(not w.isdisjoint(c) for c in rows):
                commit("complete", lit, w)
                break
            options.append((lit, w))
        else:
            # Only a fully inconclusive scan reaches this point.
            if mode == "control":
                return finish("UNKNOWN")
            for lit, w in options:
                if cap is not None and len(w) > cap:
                    continue
                if engine.certifies(lit, w, level, direct_only=mode == "autarky"):
                    commit("repair", lit, w)
                    break
            else:
                return finish("UNKNOWN")
    return finish("SAT")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input")
    cli.add_argument("--mode", choices=("control", "autarky", "repair"), default="repair")
    cli.add_argument("--level", choices=(1, 2), type=int, default=2)
    cli.add_argument("--cap", type=int, help="Skip repair proposals wider than this many variables")
    args = cli.parse_args()
    print(json.dumps(solve(*read(args.input), mode=args.mode, level=args.level,
                           cap=args.cap), indent=2))
