"""Discover fixed-target turns from complete XOR triples in arbitrary strict 3-CNF.
No target, edge list, graph, or assignment is supplied. A success means safety.
A separate check is needed to show the target was free to begin with.
"""
from itertools import combinations
from collections import defaultdict
from pathlib import Path
import argparse, json
from locks12 import make,ROOT

def equations(f):
    """Group clauses by unsigned support and parity of their forbidden word."""
    groups=defaultdict(dict)
    for j,c in enumerate(f,1):
        supp=tuple(sorted(abs(v) for v in c))
        assert len(c)==len(set(supp))==3 and supp[0]>0
        word=tuple(int(-v in c) for v in supp)
        groups[(supp,1-(sum(word)%2))][word]=j
    return [(s,h,tuple(byword[x] for x in sorted(byword)))
            for (s,h),byword in sorted(groups.items()) if len(byword)==4]

def reduce_mask(mask,rhs,used,base):
    # Pivots remove the highest variable. Accumulate unreducible free variables.
    free=0
    while mask:
        j=mask.bit_length()
        if j in base:
            other,h,w=base[j]
            mask ^= other
            rhs ^= h
            used ^= w
        else:
            q=1<<(j-1)
            free |= q
            mask ^= q
    return free,rhs,used

def discover(n,f):
    rows=equations(f)
    base={}
    for j,(s,h,_) in enumerate(rows):
        x=reduce_mask(sum(1<<(i-1) for i in s),h,1<<j,base)
        if x[0]:base[x[0].bit_length()]=x
        elif x[1]:return rows,{},x[2]
    expr={i:reduce_mask(1<<(i-1),0,0,base) for i in range(1,n+1)}
    def refute(a,b):
        x,h,u=expr[abs(a)]
        y,k,v=expr[abs(b)]
        # False literal a forces its variable to int(a < 0).
        p,q=h^int(a<0),k^int(b<0)
        if not x and p:return u
        if not y and q:return v
        if x==y and p!=q:return u^v
        return None
    candidates={v:[] for i in range(1,n+1) for v in (-i,i)}
    for j,c in enumerate(f,1):
        for v in c:
            t=-v
            if t not in candidates:continue
            a,b=(x for x in c if x!=v)
            w=refute(a,b)
            if w is None:del candidates[t]
            else:candidates[t].append((j,w))
    return rows,candidates,None

def indices(w):
    while w:
        q=w&-w
        yield q.bit_length()-1
        w^=q

def verify_proof(n,f,rows,t,proof):
    """Recheck the four forbidden patterns for each row without Gaussian elimination.
    Check the final sum by symmetric difference, independent of the solver.
    """
    assert 1<=abs(t)<=n
    opposed=[j for j,c in enumerate(f,1) if -t in c]
    assert [j for j,_ in proof]==opposed
    for j,w in proof:
        assert 0<w<1<<len(rows)
        forced={abs(a):int(a<0) for a in f[j-1] if a!=-t}
        left=set()
        right=0
        for r in indices(w):
            supp,h,source=rows[r]
            assert len(set(supp))==3 and h in (0,1)
            excluded=set()
            for idx in source:
                assert 1<=idx<=len(f)
                row=f[idx-1]
                assert len(row)==3 and {abs(v) for v in row}==set(supp)
                neg=frozenset(-v for v in row if v<0)
                assert len(neg)%2!=h
                excluded.add(neg)
            assert len(excluded)==4
            left.symmetric_difference_update(supp)
            right ^= h
        assert left<=set(forced) and sum(forced[i] for i in left)%2!=right
    return True

def read_cnf(path):
    lines=[s.split() for s in Path(path).read_text().splitlines() if s.strip() and not s.startswith('c')]
    p,cnf,n,m=lines[0]
    assert (p,cnf)==('p','cnf') and len(lines)==int(m)+1
    rows=[]
    for a,b,c,end in lines[1:]:
        row=tuple(map(int,(a,b,c)))
        assert end=='0' and all(1<=abs(x)<=int(n) for x in row)
        rows.append(row)
    return int(n),rows

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep Python assertions enabled.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',nargs='?',type=Path)
    cli.add_argument('--blocks',type=int,default=16)
    args=cli.parse_args()
    n,f=read_cnf(args.file) if args.file else make(args.blocks)[:2]
    rows,found,conflict=discover(n,f)
    print(f'{n} dials, {len(f)} clauses, {len(rows)} parity equations.')
    if conflict is not None:
        print('Detected inconsistent XOR equations. No safety claim.')
    elif not found:print('UNKNOWN. No turn certified by this method.')
    else:
        for t,proof in found.items():
            assert verify_proof(n,f,rows,t,proof)
            print('Safe target',t,'| checked clause proofs',len(proof),
                  '| equations per proof',[w.bit_count() for _,w in proof])
