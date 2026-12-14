"""A bounded conditional repair test, operating on a Note 07 Kernel.
No known solution, audit file or exact solver is an input.
"""
from itertools import product
from collections import Counter

def affected(f, w):
    """Surviving literals of clauses shortened but not satisfied by w."""
    for clause in f:
        if not w.isdisjoint(clause):
            continue
        tail = tuple(t for t in clause if -t not in w)
        if len(tail) < len(clause):
            yield tail

def next_step(k, depth=0, fixed=False, require_partial=True):
    """Return first certificate or None plus statistics. Both guard signs must pass.
    fixed=True uses one common one-seed block for both branches (matched control).
    The probe order is deterministic. A full key seen anywhere is recorded but
    never used to guide the choice or returned directly by this function.
    """
    stats = Counter()
    cache = {}
    def call(assumptions, phase):
        aa = tuple(sorted(set(assumptions),key=lambda t:(abs(t), t)))
        if aa not in cache:
            pivot, w = k.call(aa)
            if pivot == 0 and not stats['first_hit']:
                stats['first_hit'] = k.calls
                stats['first_hit_'+phase] = 1
            stats['calls_'+phase] += 1
            cache[aa]=(pivot,w)
        return cache[aa]

    def conflict(a, d):
        v, _ = call(a,'proof')
        if v < 0: return True
        if not v or not d: return False
        return conflict(a+(-v,), d-1) and conflict(a+(v,), d-1)

    for i in k.vs:
        for t in (-i,i):
            for j in k.vs:
                if j == i: continue
                stats['tested'] += 1
                choices=[]
                for g in (-j,j):
                    v, w = call((t,) if fixed else (t,g),'proposal')
                    if v < 0 or (require_partial and v == 0):
                        break
                    if not all(conflict((-t,g)+tuple(-x for x in d), depth)
                               for d in affected(k.f,w)):
                        break
                    choices.append(sorted(w, key=abs))
                if len(choices)==2:
                    stats['calls']=k.calls
                    return dict(target=t, guard=j, blocks=choices), dict(stats)
    stats['calls']=k.calls
    return None, dict(stats)

def parity(scopes, rhs):
    """Translate XOR checks, including zeros on RHS, into ordinary clauses."""
    clauses=[]
    for vs,b in zip(scopes,rhs,strict=True):
        for bits in product([0,1],repeat=len(vs)):
            if sum(bits)%2 != b:
                clauses.append(tuple(-i if x else i for i,x in zip(vs,bits)))
    return clauses

def examples():
    triples=[(1,2,3),(3,4,5)]
    grid=[(1,2,3),(4,5,6),(7,8,9),(1,4,7),(2,5,8),(3,6,9)]
    return {
        'five': [c for vs in triples for c in (vs,tuple(-x for x in vs))],
        'even_odd': parity(triples,[0,1]),
        'grid': parity(grid,[0]*6),
        'grid_odd':parity(grid,[0]*5+[1])
    }
