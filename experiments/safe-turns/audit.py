"""Reproducible finite checks for the safe-turn bounds. Run without -O."""
from collections import defaultdict
from functools import lru_cache
from itertools import product, combinations
from math import comb, log2, inf
from fractions import Fraction
from pathlib import Path
from random import Random
import argparse
import json
from safe_turn import (CORE, dimacs, equality_test, evaluate, family,
                       find_rule, load_dimacs, with_copies)

SEED = 9132026
WORDS = ('0000', '0001', '0110', '1011', '1101', '1110')


def models(F, n):
    """Independent integer evaluator. DIMACS dial 1 is the low bit."""
    forbidden = [(sum(1 << (abs(l)-1) for l in row),
                  sum(1 << (-l-1) for l in row if l < 0)) for row in F]
    return frozenset(z for z in range(1 << n)
                     if all((z & mask) != pat for mask, pat in forbidden))


def as_text(x, n):
    return f'{x:0{n}b}'[::-1]


def can_translate(cell, target, value):
    dst = {x for x in cell if bool(x & target) == value}
    src = cell - dst
    if not src:
        return True
    if len(dst) < len(src):
        return False
    possible = None
    for x in src:
        shifts = {x ^ y for y in dst}
        possible = shifts if possible is None else possible.intersection(shifts)
        if not possible:
            return False
    return True


def fixed_test(keys, target, value, guards):
    groups = defaultdict(set)
    for key in keys:
        groups[key & guards].add(key)
    # Each group fixes every guard. All shifts within it leave them alone.
    return all(can_translate(group, target, value) for group in groups.values())


def adaptive_costs(keys, n, target, value):
    """Minimize worst depth and total reads on source keys separately."""
    @lru_cache(None)
    def cost(cell):
        if can_translate(cell, target, value):
            return 0, 0
        count = sum(bool(x & target) != value for x in cell)
        if 2*count > len(cell):
            return inf, inf
        worst, total = inf, inf
        for j in range(n):
            q = 1 << j
            if q == target:
                continue
            yes = frozenset(x for x in cell if x & q)
            if not yes or yes == cell:
                continue
            a, b = cost(yes)
            if a == inf:
                continue
            c, d = cost(cell - yes)
            worst = min(worst, 1+max(a, c))
            total = min(total, count+b+d)
        return worst, total
    depth, total = cost(keys)
    if depth == inf:
        return None, None
    return depth, Fraction(total, sum(bool(x & target) != value for x in keys))


def full_audit(F, n):
    keys = models(F, n)
    assert keys and all(2*sum((x >> j) & 1 for x in keys) == len(keys) for j in range(n))
    hits = [0]*n
    turns = set()
    total = 0
    tree, avg = {}, {}
    for j in range(n):
        for v in (0, 1):
            bit = 1 << j
            turn = (j+1)*(2*v-1)
            for G in range(1 << n):
                if bit & G:
                    continue
                total += 1
                if fixed_test(keys, bit, v, G):
                    hits[G.bit_count()] += 1
                    turns.add(turn)
            dep, expectation = adaptive_costs(keys, n, bit, v)
            if dep is not None:
                tree[turn] = dep
                avg[turn] = expectation
    assert total == 2*n*(1 << (n-1))
    return dict(n=n, clauses=len(F), working_keys=len(keys), choices=total,
                feasible_by_guard_count=hits, feasible_targets=sorted(turns),
                fixed_min=next((i for i, h in enumerate(hits) if h), None),
                adaptive_min=min(tree.values(), default=None),
                adaptive_targets=sorted(tree),
                min_mean=str(min(avg.values())) if avg else None)


def check_small():
    result = {}
    for n in (1, 2, 3):
        fails = 0
        for index in range(1, 1 << (1 << n)):
            keys = frozenset(i for i in range(1 << n) if index & (1 << i))
            if not any(fixed_test(keys, 1 << j, v, G)
                       for j in range(n) for v in (0, 1)
                       for G in range(1 << n) if not (G & (1 << j))):
                fails += 1
        result[n] = dict(nonempty_relations=index, no_rule=fails)
    return result


def check_core():
    words = sorted(as_text(x, 4) for x in models(CORE, 4))
    assert tuple(words) == WORDS
    counts = []
    for t in (0, 1):
        local = [w + w[t+1] for w in words]
        counts.append([[sum(w[i] == w[j] for w in local) for j in range(5)]
                       for i in range(5)])
    for i, j in combinations(range(5), 2):
        assert (counts[0][i][j]-3)*(counts[1][i][j]-3) > 0
    assert {w[1:3] for w in words} == {'00','01','10','11'}
    assert all((int(w[1]) ^ int(w[2])) == (int(w[0]) & int(w[3])) for w in words)
    assert sum(w[1] != w[2] for w in words) == 2
    h = -(1/3)*log2(1/3)-(2/3)*log2(2/3)
    return dict(words=words, agreements_by_switch=counts,
                entropy_bits_per_block=round(h,10))


def check_probes():
    out = []
    for n in range(6, 11):
        for dense in (False, True):
            base, candidates = equality_test(n, dense)
            assert len(base) == len(set(base))
            assert len(candidates) == (comb(n,3)-n if dense else 2*n)
            assert models(base, n) == {0, (1 << n)-1}
            for index in candidates:
                for sign in (-1, 1):
                    F = base.copy()
                    F[index] = tuple(sign*abs(l) for l in F[index])
                    assert models(F, n) == {0 if sign < 0 else (1 << n)-1}
            out.append(dict(n=n, dense=dense, m=len(base),
                            slots=len(candidates), pairs_checked=len(candidates)))
    return out


def scramble(F, n, rng):
    perm = list(range(1, n+1))
    rng.shuffle(perm)
    rename = {i: (z if rng.randrange(2) else -z) for i, z in enumerate(perm, 1)}
    out = []
    for row in F:
        r = [rename[abs(l)]*(1 if l > 0 else -1) for l in row]
        rng.shuffle(r)
        out.append(tuple(r))
    rng.shuffle(out)
    return out, rename


def discovery(reps, save=None):
    rng = Random(SEED)
    out = []
    for k in (1, 2, 3, 5, 10, 20, 100, 1000):
        n, F = 5*k+1, family(k)
        assert len(F) == len(set(F)) == 10*k
        record = dict(k=k, n=n, m=len(F), scrambles=reps, found=0,
                      source_keys_checked=0, damaged_rejected=0)
        for rep in range(reps):
            shuffled, rename = scramble(F, n, rng)
            rule = find_rule(shuffled)  # no generator metadata given
            assert rule is not None and rule.switch == abs(rename[1])
            assert set(rule.readings()) == {abs(rename[5*j+i]) for j in range(k)
                                            for i in (3, 4)}
            assert len(rule.links) == k
            record['found'] += 1
            # Delete one switch clause. This sufficient test should now decline.
            damaged = list(shuffled)
            damaged.remove(next(r for r in damaged if rename[1] in r))
            assert find_rule(damaged, target=rule.switch) is None
            record['damaged_rejected'] += 1
            # Only now generate keys for post hoc validation.
            for t in (0, 1):
                samples = (product(WORDS, repeat=k) if k <= 2 else
                           ([rng.choice(WORDS) for _ in range(k)] for _ in range(4)))
                for blocks in samples:
                    raw = str(t)+''.join(w+w[t+1] for w in blocks)
                    key = {abs(rename[i]): int(b) ^ int(rename[i]<0)
                           for i, b in enumerate(raw, 1)}
                    assert evaluate(shuffled, key)
                    old = key[rule.switch]
                    assert rule.repair(key, old) == key
                    repaired = rule.repair(key, 1-old)
                    assert repaired[rule.switch] == 1-old and evaluate(shuffled, repaired)
                    assert rule.repair(repaired, old) == key
                    record['source_keys_checked'] += 1
            if rep == 0 and k == 20 and save:
                path = save / 'scrambled101.cnf'
                path.write_text(dimacs(shuffled), encoding='utf-8')
                assert load_dimacs(path) == shuffled
        out.append(record)
    return out


def check_hardness():
    """All subsets of the eight sign variants on three variables, including empty."""
    sat_count = 0
    clauses = [tuple(i*s for i, s in enumerate(signs, 1))
               for signs in product((1,-1), repeat=3)]
    # Exhaustively enumerate the original variables and all auxiliary bits.
    for z in range(256):
        H = [r for i, r in enumerate(clauses) if z & (1 << i)]
        sat = bool(models(H, 3))
        sat_count += int(sat)
        s, j, p = 4, 5, 6
        F = [cl for w, (a,b,c) in enumerate(H, 7)
             for cl in [(-s, a, w), (-w, b, c)]]
        gate = [(-s, -j, p), (-s, -j, -p)]
        keys = models(F+gate, 6+len(H))
        assert keys and any(x & 16 for x in keys) and any(not x & 16 for x in keys)
        assert any(x & 8 for x in keys) == sat
        works = all((x ^ 16) in keys for x in keys if not x & 16)
        assert works == (not sat)
        assert (2*sum(bool(x & 16) for x in keys) < len(keys)) == sat
    return dict(inputs=256, satisfiable=sat_count, unsatisfiable=256-sat_count)


def run(reps=50, save=None):
    if not __debug__:
        raise SystemExit('Run without optimization to keep checks enabled.')
    if save:
        save.mkdir(parents=True, exist_ok=True)
    instances = [('core', list(CORE), 4, None),
                 ('core_copy', with_copies(CORE, 4, 1, 1, 2), 5, None),
                 ('one', family(1), 6, 2), ('one_copy', family(1, 1), 7, 2),
                 ('two', family(2), 11, 4)]
    finite = {}
    for name, F, n, expected in instances:
        a = full_audit(F, n)
        assert a['fixed_min'] == a['adaptive_min'] == expected
        assert a['min_mean'] == (str(Fraction(3*expected,4)) if expected else None)
        assert a['feasible_targets'] == a['adaptive_targets'] == ([-1,1] if expected else [])
        finite[name] = a
        if save:
            (save / (name+'.cnf')).write_text(dimacs(F), encoding='utf-8')
    return dict(seed=SEED, local_check=check_core(), small=check_small(),
                exact=finite, probes=check_probes(), reductions=check_hardness(),
                discovery=discovery(reps, save))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reps', type=int, default=50)
    parser.add_argument('--save', type=Path, help='directory for CNF and JSON files')
    opts = parser.parse_args()
    if opts.reps <= 0:
        parser.error('need at least one scramble per size')
    result = run(opts.reps, opts.save)
    contents = json.dumps(result, indent=2, sort_keys=True)+'\n'
    if opts.save:
        (opts.save / 'results.json').write_text(contents, encoding='utf-8')
    print(contents, end='')
