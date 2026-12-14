"""Conditional XOR repairs for a constructed class of 3-CNF formulas.

Python 3.10+ with no dependencies. The public find_rule() function takes only
clauses. Keys and sampling live in the separate audit script. DIMACS variables
are numbered from 1. Settings are dicts mapping positive indices to 0 or 1.
"""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from itertools import combinations
import argparse

CORE = ((1, 2, -3), (1, -2, 3), (-1, 2, 3), (-1, 2, 4),
        (-1, 3, 4), (-2, -3, -4))


def family(k, padding=0):
    """Switch number 1, then k copies of (a,b,c,d,y). Optional copies of a1."""
    if k < 1 or padding < 0:
        raise ValueError('need at least one block and nonnegative padding')
    t = 1
    out = []
    for j in range(k):
        a, b, c, d, y = range(5*j+2, 5*j+7)
        out.extend(tuple(l + (a-1 if l > 0 else 1-a) for l in clause)
                   for clause in CORE)
        out.extend([(t, -y, b), (t, y, -b), (-t, -y, c), (-t, y, -c)])
    return with_copies(out, 5*k+1, padding, 2, 3)


def with_copies(clauses, n, count, a, b):
    out = list(clauses)
    for p in range(n+1, n+1+count):
        for z in (b, -b):
            out.extend([(-a, p, z), (a, -p, z)])
    return out


def equality_test(n, dense=False):
    """Return a neutral equality cycle and filler positions for the probe proof."""
    if n < 6:
        raise ValueError('need at least 6 variables')
    out, used = [], set()
    for i in range(n):
        a, b, c = i+1, (i+1) % n+1, (i+2) % n+1
        out.extend([(-a, b, c), (-a, b, -c)])
        used.add(tuple(sorted((a, b, c))))
    for a, b, c in combinations(range(1, n+1), 3):
        if (a, b, c) not in used:
            out.append((-a, b, c))
            if not dense and len(out) == 4*n:
                break
    return out, range(2*n, len(out))


def evaluate(clauses, key):
    return all(any(key[abs(l)] == int(l > 0) for l in clause) for clause in clauses)


@dataclass(frozen=True)
class Rule:
    switch: int
    # (output y, partner at switch 0, partner at switch 1, optional inversion)
    links: tuple

    def readings(self):
        return sorted({i for _, b, c, _ in self.links for i in (b, c)})

    def flips(self, bits):
        """Source side only. Requires just the indicated stable readings."""
        return (self.switch,) + tuple(y for y, b, c, p in self.links
                                     if bits[b] ^ bits[c] ^ p)

    def repair(self, key, value=1):
        result = dict(key)
        if key[self.switch] != value:
            for z in self.flips(key):
                result[z] ^= 1
        return result


def _candidate(clauses, positions, t):
    """A sound sufficient condition. Its failure is inconclusive."""
    ids = positions[t]
    if len(ids) % 4:
        return None
    # For y to be rewritten, its complete occurrence list must be in
    # the switch clauses. A clause must use three distinct variables.
    possible = {abs(l) for j in ids for l in clauses[j] if abs(l) != t
                and len(positions[abs(l)]) == 4}
    matched = set()
    links = []
    for y in possible:
        rows = [[], []]
        for j in positions[y]:
            clause = clauses[j]
            if t not in clause and -t not in clause:
                break
            branch = int(-t in clause)
            partner = next(l for l in clause if abs(l) not in (t, y))
            rows[branch].append((int(y in clause), partner))
        else:
            # Under t=v, both residual clauses must say y equals a signed bit.
            pair = []
            for row in rows:
                if len(row) != 2:
                    break
                (u, w), (u2, w2) = row
                if u == u2 or w != -w2:
                    break
                pair.append((abs(w), int(u == int(w > 0))))
            if len(pair) == 2:
                if matched.intersection(positions[y]):
                    return None
                matched.update(positions[y])
                (b, f0), (c, f1) = pair
                links.append((y, b, c, f0 ^ f1))
    if len(matched) != len(ids) or not links:
        return None
    result = Rule(t, tuple(sorted(links)))
    if {y for y, *_ in links}.intersection(result.readings()):
        return None
    return result


def find_rule(clauses, target=None):
    """Discover a selector repair, or None for UNKNOWN. No SAT queries.

    A trial inspects only clauses incident to a proposed switch plus at most
    four occurrences per candidate output. The occurrence index is built once.
    """
    positions = defaultdict(list)
    for j, clause in enumerate(clauses):
        if (len(clause) != 3 or len({abs(l) for l in clause}) != 3 or
                any(l == 0 for l in clause)):
            raise ValueError('expected triples on distinct nonzero variables')
        for l in clause:
            positions[abs(l)].append(j)
    trials = [target] if target is not None else sorted(positions,
                                                       key=lambda i: (-len(positions[i]), i))
    for t in trials:
        if t in positions:
            ans = _candidate(clauses, positions, t)
            if ans is not None:
                return ans
    return None


def dimacs(clauses):
    n = max(abs(l) for clause in clauses for l in clause)
    return 'p cnf %d %d\n' % (n, len(clauses)) + ''.join(
        ' '.join(map(str, clause)) + ' 0\n' for clause in clauses)


def load_dimacs(path):
    clauses, row = [], []
    n = m = None
    for line in path.read_text(encoding='utf-8').splitlines():
        s = line.split()
        if not s or s[0] == 'c':
            continue
        if s[0] == 'p':
            if s[1] != 'cnf' or n is not None:
                raise ValueError('expected one p cnf header')
            n, m = map(int, s[2:])
            continue
        for z in map(int, s):
            if z:
                row.append(z)
            else:
                clauses.append(tuple(row))
                row = []
    if row or m != len(clauses) or any(abs(l) > n for cl in clauses for l in cl):
        raise ValueError('invalid header, count, literal or terminator')
    return clauses


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--blocks', type=int, default=2)
    group.add_argument('--cnf', type=Path)
    parser.add_argument('--write-cnf', type=Path)
    args = parser.parse_args()
    F = load_dimacs(args.cnf) if args.cnf else family(args.blocks)
    if args.write_cnf:
        args.write_cnf.write_text(dimacs(F), encoding='utf-8')
    rule = find_rule(F)
    if rule is None:
        print('UNKNOWN. This recognizer did not certify a turn.')
    else:
        print('Certified switch:', rule.switch, 'in either direction')
        print('Distinct unchanged inputs:', len(rule.readings()))
        print('Output equations:', len(rule.links))
        for y, b, c, p in rule.links[:10]:
            print(f'Flip x{y} when x{b} XOR x{c}' + (' XOR 1' if p else '') + ' = 1')
        if len(rule.links) > 10:
            print('... remaining output equations omitted')
        print('Commit only the switch. Satisfiability itself remains to be checked.')
