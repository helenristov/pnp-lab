"""Discover an adaptive repair from the clauses alone. Standard Python 3.10+.

Search heuristic for small parity-rich CNF, sound but incomplete. No list of
keys, SAT solver, or input-specific target or guard IDs are used. Only unit
propagation is used for proving the repairs. Run with --help for usage.
"""
from collections import defaultdict, Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse
import json
from safe_turn import load_dimacs


def parity_scopes(F):
    forbidden = defaultdict(set)
    for row in F:
        scope = frozenset(map(abs, row))
        forbidden[scope].add(frozenset(l for l in row if l < 0))
    return {s for s, patterns in forbidden.items() if len(patterns) == 4
            and len({len(u) % 2 for u in patterns}) == 1}


def contradiction(F, assumptions):
    """Refute by unit propagation. False means inconclusive."""
    a = set(assumptions)
    if any(-x in a for x in a):
        return True
    while True:
        before = len(a)
        for clause in F:
            if not a.isdisjoint(clause):
                continue
            open_lits = [x for x in clause if -x not in a]
            if not open_lits:
                return True
            if len(open_lits) == 1:
                a.add(open_lits[0])
        if len(a) == before:
            return False


def candidates(ids, scopes):
    atoms = []
    for i in range(1, 5):
        for subset in combinations(ids, i):
            m = frozenset(subset)
            if all(len(m & group) % 2 == 0 for group in scopes):
                atoms.append(m)
    masks = set(atoms)
    masks.update(a ^ b for a, b in combinations(atoms, 2))
    return sorted(masks, key=lambda m: (len(m), sorted(m)))


def discover(F, depth=2):
    if depth < 0 or any(len(c) != 3 or len(set(map(abs, c))) != 3 for c in F):
        raise ValueError('use nonnegative depth and triples of distinct dials')
    ids = sorted({abs(l) for c in F for l in c})
    scopes = parity_scopes(F)
    if not scopes:
        return None
    # These groups are preserved exactly by every candidate. Test the rest.
    ordinary = [c for c in F if frozenset(map(abs, c)) not in scopes]
    count = Counter(l for c in ordinary for l in c)
    targets = sorted(ids+[-i for i in ids], key=lambda i:
                     (count[-i]-count[i], -count[i], abs(i), i))
    masks = candidates(ids, scopes)
    @lru_cache(None)
    def clash(a):
        return contradiction(F, a)

    def proves(d, path):
        for c in ordinary:
            if not any(abs(x) in d for x in c):
                continue
            premise = path.union(x if abs(x) in d else -x for x in c)
            if not clash(premise):
                return False
        return True

    for t in targets:
        choices = [d for d in masks if abs(t) in d]
        if not choices:
            continue
        @lru_cache(None)
        def visit(gs):
            used = {abs(x) for x in gs}
            for d in choices:
                if d.isdisjoint(used) and proves(d, gs | {-t}):
                    return dict(flip=sorted(d))
            if len(gs) < depth:
                for i in ids:
                    if i == abs(t) or i in used:
                        continue
                    left = visit(gs | {-i})
                    if left is None:
                        continue
                    right = visit(gs | {i})
                    if right is not None:
                        return dict(read=i, zero=left, one=right)
            return None
        cert = visit(frozenset())
        if cert is not None:
            return dict(target=t, tree=cert, parity_groups=len(scopes),
                        candidates=len(masks), distinct_probes=clash.cache_info().currsize)
    return None


def verify(F, result):
    """Recheck every touched clause at each leaf, including parity clauses."""
    if not result:
        return None
    t = result['target']
    ids = {abs(x) for c in F for x in c}
    if abs(t) not in ids:
        return None
    def check(node, path):
        read = {abs(x) for x in path}
        if 'read' in node:
            i = node['read']
            if i not in ids or i in read or i == abs(t):
                return None
            a = check(node['zero'], path | {-i})
            b = check(node['one'], path | {i})
            if a is None or b is None:
                return None
            return a+b
        d = frozenset(node['flip'])
        if not d <= ids or not d.isdisjoint(read) or abs(t) not in d:
            return None
        checks = 0
        for c in F:
            if d.isdisjoint(map(abs,c)):
                continue
            a = set(path)
            a.add(-t)
            for x in c:
                a.add(x if abs(x) in d else -x)
            if not contradiction(F, a):
                return None
            checks += 1
        return checks
    return check(result['tree'], set())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, nargs='?',
                        default=Path(__file__).parent/'inputs'/'barrier.cnf')
    parser.add_argument('--depth', type=int, default=2)
    args = parser.parse_args()
    F = load_dimacs(args.input)
    rule = discover(F, args.depth)
    if rule:
        rule['clause_checks'] = verify(F, rule)
        if rule['clause_checks'] is None:
            raise RuntimeError('certificate verification failed')
        print(json.dumps(rule, indent=2, sort_keys=True))
    else:
        print('UNKNOWN. No repair found in this search.')
