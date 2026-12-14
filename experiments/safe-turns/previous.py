"""Depth-limited exhaustive check on the two Note 08 examples. No SAT package."""
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
from safe_turn import load_dimacs, find_rule
from audit import models, fixed_test
import json

def keys_for_grids(F,n):
    # Generate every local solution for the separate nine-variable grids.
    groups = []
    for offset in range(0,n,9):
        local = [tuple(x-offset if x>0 else x+offset for x in clause)
                 for clause in F if all(offset < abs(x) <= offset+9 for x in clause)]
        groups.append(sorted(x << offset for x in models(local,9)))
    return tuple(x for x in map(sum,product(*groups))
            if all(any(bool((x>>(abs(l)-1))&1)==(l>0) for l in c) for c in F))

def tree(keys, n, t, k):
    flag = 1 << (abs(t)-1)
    @lru_cache(None)
    def visit(g, v, remaining):
        src = []
        dst = set()
        for x in keys:
            if x & g != v:
                continue
            if bool(x & flag) == (t>0):
                dst.add(x)
            else:
                src.append(x)
        if len(src)>len(dst):
            return None
        if not src:
            return dict(empty=True)
        for z in sorted(dst):
            d = src[0]^z
            if all(x^d in dst for x in src):
                return dict(flip=[i+1 for i in range(n) if d>>i&1])
        if remaining:
            for j in range(n):
                q = 1 << j
                if (g | flag) & q:
                    continue
                left = visit(g|q, v, remaining-1)
                if left is not None:
                    right = visit(g|q, v|q, remaining-1)
                    if right is not None:
                        return dict(read=j+1, zero=left, one=right)
        return None
    return visit(0,0,k)


def verify(keys, t, result):
    target = 1 << (abs(t)-1)
    total = 0
    keys = set(keys)
    for x in keys:
        if bool(x&target) == (t>0):
            continue
        node, guards = result, 0
        while 'read' in node:
            g = 1 << (node['read']-1)
            assert not g & (guards | target)
            guards |= g
            node = node['one' if x&g else 'zero']
        d = sum(1<<(i-1) for i in node['flip'])
        assert d&target and not d&guards and x^d in keys
        total += guards.bit_count()
    return total

def run():
    out = []
    for name,n,count,upper in [('challenge',18,92,1),('barrier',27,1221,3)]:
        F=load_dimacs(Path(__file__).parent / 'inputs'/ (name+'.cnf'))
        keys=keys_for_grids(F,n)
        assert len(keys)==count and find_rule(F) is None
        # Exhaust all smaller fixed guard counts. Use the prior three-guard
        # set only to exhibit the upper bound on the 27-dial input.
        fixed_checks = []
        for depth in range(upper):
            tested = 0
            for j in range(n):
                for v in (0, 1):
                    for gs in combinations([q for q in range(n) if q != j], depth):
                        tested += 1
                        assert not fixed_test(keys, 1<<j, v, sum(1<<q for q in gs))
            fixed_checks.append(tested)
        i, guards = (1,[4]) if n==18 else (18,[1,21,24])
        assert fixed_test(keys, 1<<(i-1), 1, sum(1<<(q-1) for q in guards))
        attempts = []
        for k in range(upper+1):
            hits=[]
            for t in [i for i in range(-n,n+1) if i]:
                if 2*sum(bool(x & (1<<(abs(t)-1)))==(t>0) for x in keys)<count:
                    continue
                result=tree(keys,n,t,k)
                if result is not None:
                    total=verify(keys,t,result)
                    hits.append(dict(target=t,tree=result,reads=total))
                    break
            attempts.append(dict(depth=k,feasible=bool(hits)))
            if hits:
                break
        assert hits
        out.append(dict(name=name,keys=count,tests=attempts,witness=hits[0],
                        fixed_lower_checks=fixed_checks, fixed_min=upper))
    return out

if __name__ == '__main__':
    if not __debug__: raise SystemExit('Use assertions.')
    print(json.dumps(run(), indent=2, sort_keys=True))
