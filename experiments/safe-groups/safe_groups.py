"""Search for small autarkies in CNF of width at most three. No SAT oracle.

A signed literal in a group sets that literal true. Steps remove entire clauses.
A deferred dial takes its value only when undoing the steps in reverse order.
"""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import argparse
import json


def variables(clauses):
    return {abs(lit) for clause in clauses for lit in clause}


def validate(n, clauses):
    if n < 0 or any(len(c) > 3 or len(set(map(abs, c))) != len(c)
                    or any(not 1 <= abs(x) <= n for x in c) for c in clauses):
        raise ValueError("Use clauses with up to three distinct dials in 1..n.")


def read_cnf(path):
    header, row, clauses = None, [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[0] == "p":
            if header is not None or fields[:2] != ["p", "cnf"] or len(fields) != 4:
                raise ValueError("Expected a single p cnf header")
            header = tuple(map(int, fields[2:]))
            continue
        for literal in map(int, fields):
            if literal:
                row.append(literal)
            else:
                clauses.append(tuple(row))
                row = []
    if header is None or row or header[1] != len(clauses):
        raise ValueError("Check the DIMACS header, clause count and 0 terminators.")
    validate(header[0], clauses)
    return header[0], clauses


def verify(clauses, bits):
    return all(any(bits[abs(x)] == int(x > 0) for x in c) for c in clauses)


def bit_string(n, bits):
    return ''.join(str(bits[i]) for i in range(1, n + 1))


def occurrences(clauses):
    index = defaultdict(list)
    for c in clauses:
        for x in c:
            index[x].append(c)
    return {x: tuple(rows) for x, rows in index.items()}


def find_group(clauses, cap):
    """Return one bounded autarky (or None), and the number of search nodes.

    Start from each literal on an active variable. Only obligations newly
    created by a false literal need to be appended. A pre-existing obligation
    can disappear when any of its literals becomes true.
    """
    if cap < 1:
        raise ValueError("A group needs at least one dial.")
    index = occurrences(clauses)
    nodes = 0
    for dial in sorted(variables(clauses)):
        for seed in (-dial, dial):
            stack = [((seed,), index.get(-seed, ()))]
            while stack:
                chosen, pending = stack.pop()
                nodes += 1
                live = set(chosen)
                # Each pending clause was touched. At most two dials remain.
                next_clause = next((c for c in pending if live.isdisjoint(c)), None)
                if next_clause is None:
                    return tuple(sorted(chosen, key=abs)), nodes
                if len(chosen) == cap:
                    continue
                for x in reversed(next_clause):
                    if -x not in live:
                        stack.append((chosen + (x,), pending + index.get(-x, ())))
    return None, nodes


def deferrable(clauses):
    """Return a dial whose two polarities have only tautological resolvents.

    If a neighbor setting required both values, one positive and one negative
    clause would have all their other literals false at the same time.
    """
    index = occurrences(clauses)
    for v in sorted(variables(clauses)):
        pos, neg = index.get(v, ()), index.get(-v, ())
        if all(any(x != v and -x in b for x in a) for a in pos for b in neg):
            return v
    return None


@dataclass(frozen=True)
class Step:
    kind: str
    values: tuple[int, ...]  # signed literals for fix, unsigned variable for defer
    removed: tuple[tuple[int, ...], ...]


@dataclass
class Reduction:
    n: int
    steps: list[Step]
    rest: list[tuple[int, ...]]
    nodes: int

    def extend(self, residual_bits=None):
        """Lift a satisfying residual assignment, filling unused variables with 0."""
        out = {} if residual_bits is None else dict(residual_bits)
        if (any(not 1 <= v <= self.n or b not in (0, 1) for v, b in out.items())
                or not variables(self.rest).issubset(out) or not verify(self.rest, out)):
            raise ValueError("A complete key for the residual clauses is required.")
        used = {abs(x) for step in self.steps for x in step.values}
        for v in range(1, self.n + 1):
            if v not in used:
                out.setdefault(v, 0)
        for step in reversed(self.steps):
            if step.kind == 'fix':
                out.update({abs(x): int(x > 0) for x in step.values})
            else:
                v, = step.values
                for bit in (0, 1):
                    out[v] = bit
                    if verify(step.removed, out):
                        break
                else:
                    raise AssertionError('Invalid deferred step')
            if not verify(step.removed, out):
                raise AssertionError("Reconstruction failed")
        return out


def reduce_lock(n, clauses, cap=5, defer=False):
    """Delete complete groups only. A nonempty remainder means UNKNOWN."""
    if cap < 1:
        raise ValueError("A group needs at least one dial.")
    rest = list(map(tuple, clauses))
    validate(n, rest)
    steps = []
    nodes = 0
    while rest:
        group, visited = find_group(rest, cap)
        nodes += visited
        kind = 'fix'
        if group is None:
            v = deferrable(rest) if defer else None
            if v is None:
                break
            kind, group = 'defer', (v,)
        support = set(map(abs, group))
        removed, keep = [], []
        for c in rest:
            (keep if support.isdisjoint(map(abs, c)) else removed).append(c)
        if not removed or (kind == 'fix' and not all(set(group).intersection(c) for c in removed)):
            raise AssertionError("Invalid reduction")
        steps.append(Step(kind, group, tuple(removed)))
        rest = keep
    return Reduction(n, steps, rest, nodes)


def describe(n, clauses, cap, defer):
    result = reduce_lock(n, clauses, cap, defer)
    count = len(clauses)
    notes = []
    for step in result.steps:
        count -= len(step.removed)
        notes.append(dict(action=step.kind, literals=step.values,
                          removed=len(step.removed), remaining=count))
    key = None
    if not result.rest:
        bits = result.extend()
        if not verify(clauses, bits):
            raise AssertionError("Invalid witness")
        key = bit_string(n, bits)
    return dict(dials=n, clauses=len(clauses), cap=cap, allow_deferral=defer,
                steps=notes, active_remaining=len(variables(result.rest)),
                clauses_remaining=len(result.rest), group_nodes=result.nodes,
                status='SAT' if key is not None else 'UNKNOWN', key=key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--cap', type=int, default=5)
    parser.add_argument('--defer', action='store_true')
    args = parser.parse_args()
    print(json.dumps(describe(*read_cnf(args.file), args.cap, args.defer), indent=2))
