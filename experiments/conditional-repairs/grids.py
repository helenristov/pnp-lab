"""Standalone structured controls. First perform local proofs. Enumerate only for audit."""
from itertools import product, combinations
from conditional import examples
import json

def make(hard):
    extra=([(3,-4,-6),(3,6,-8),(5,-7,-8),(-2,-6,7)] if hard else [(1,2,4),(2,4,5)])
    left=examples()['grid']+extra
    right=[tuple(t+(9 if t>0 else -9) for t in c) for c in left]
    return left+right+[(1,10,11)]

def bit(t):
    return 1<<(abs(t)-1)

def true(x,t):
    return bool(x & bit(t)) == (t>0)

def literal_bits(x,n):
    return [i for i in range(1,n+1) if x&bit(i)]

def scopes(f):
    """Each clause group on the same <=3 variables has at most eight rows."""
    rel={}
    for c in f:
        support=sum(bit(t) for t in c)
        if support not in rel:
            rel[support]={sum(s*bit(t) for t,s in zip(c,b)) for b in product((0,1),repeat=len(c))}
        rel[support].discard(sum(bit(t) for t in c if t<0))
    return rel

def subsets(mask):
    d=mask
    while True:
        yield d
        if not d:break
        d=(d-1)&mask

def linear(eq):
    """One solution of binary linear equations. Free coordinates are set to zero."""
    pivots={}
    for p,b in eq:
        while p:
            j=p.bit_length()
            if j not in pivots:
                pivots[j]=p,b
                break
            a,c=pivots[j]
            p^=a
            b^=c
        if not p and b:return None
    x=0
    for j,(p,b) in sorted(pivots.items()):
        if (p&x).bit_count()%2!=b: x|=bit(j)
    return x

def find_mask(rel,t,g=0):
    """Map every key satisfying -t and optional g to t while keeping g.
    Use local truth tables, then solve their necessary parity equations.
    The final test against the actual tables is mandatory.
    """
    eq=[(bit(t),1)]
    if g:eq.append((bit(g),0))
    tables=[]
    for support,allowed in rel.items():
        old=[x for x in allowed if (not (bit(t)&support) or true(x,-t))
             and (not g or not (bit(g)&support) or true(x,g))]
        valid=[d for d in subsets(support) if all((x^d) in allowed for x in old)]
        if not valid:return None
        tables.append((support,valid))
        for p in subsets(support):
            b={(p&d).bit_count()%2 for d in valid}
            if p and len(b)==1:eq.append((p,b.pop()))
    x=linear(eq)
    if x is not None and all((x&s) in a for s,a in tables):
        assert x&bit(t) and (not g or not x&bit(g))
        return x
    return None

def mask_step(f,n,guarded=False):
    rel=scopes(f)
    for i in range(1,n+1):
        for t in (-i,i):
            for g in (range(1,n+1) if guarded else [0]):
                if i==g:continue
                masks=[find_mask(rel,t,h) for h in ((-g,g) if g else (0,))]
                if None not in masks:
                    return t,g,masks
    return None

def all_keys(f,n):
    """Exact audit. No call from the bounded mask search."""
    pairs=[(sum(bit(t) for t in c if t>0),sum(bit(t) for t in c if t<0)) for c in f]
    return {x for x in range(1<<n) if all(x&a or ~x&b for a,b in pairs)}

def analyze(hard):
    f=make(hard)
    n=18
    mask=mask_step(f,n)
    guarded=mask_step(f,n,True)
    keys=all_keys(f,n)
    assert len(keys)==(92 if hard else 157)
    distance=min((x^y).bit_count() for x,y in combinations(keys,2))
    assert distance==4
    for step in [mask,guarded]:
        if not step:continue
        t,g,m=step
        for x in keys:
            if not true(x,t):
                y=x^m[int(bool(g and true(x,g)))]
                assert y in keys and true(y,t)
    # Every valid fixed XOR mask sends one particular source key to a target
    # key. Thus testing the differences to all target keys is exhaustive.
    total=0
    possible=0
    for i in range(1,n+1):
        for t in [-i,i]:
            before=sorted(x for x in keys if not true(x,t))
            after=keys-set(before)
            assert before and after
            works=[y^before[0] for y in after if all((x^y^before[0]) in after for x in before)]
            total+=len(works)
            possible+=int(bool(works))
    assert total==(0 if hard else 32)
    if hard: assert not mask
    else: assert mask
    def show(step):
        if not step:return None
        t,g,m=step
        return dict(target=t,guard=g,flips=[literal_bits(x,n) for x in m])
    return dict(clauses=len(f),key_count=len(keys),distance=distance,
                valid_target_mask_pairs=total,targets_with_a_mask=possible,
                found=show(mask),found_with_guard=show(guarded))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions.')
    print(json.dumps([analyze(hard) for hard in [False,True]],indent=2))
