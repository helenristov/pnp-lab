"""Strict 3-CNF locks encoding a parity graph, one cut edge, and a target.
Vertex IDs start at zero. Dial IDs and CNF clause numbers start at one.
"""
from itertools import product
from random import Random
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'baseline'))
from locks import valid, formulas
from search import Probe
from verify import Checker

def parity(row,rhs):
    """Four clauses rule out the four forbidden assignments."""
    assert len(set(row))==3 and all(v>0 for v in row)
    return [tuple(-v if bit else v for v,bit in zip(row,choice))
            for choice in product((0,1),repeat=3) if sum(choice)%2!=rhs]

def make(k,matching=None):
    """Take a 2k-cycle, add a matching, open the closing cycle edge.
    Each matching edge has its own dial even where endpoints are repeated.
    """
    assert k>=1
    order=list(range(2*k))
    matching=matching or list(zip(order[::2],order[1::2]))
    assert sorted(v for pair in matching for v in pair)==order
    edges=[(i,i+1) for i in range(2*k-1)]+list(matching)
    u,s,t=1,2,3
    at=[[] for _ in order]
    at[0].append(s)
    at[-1].append(t)
    for v,(a,b) in enumerate(edges,4):
        at[a].append(v)
        at[b].append(v)
    f=[c for j,r in enumerate(at) for c in parity(r,int(j==0))]
    f.extend([(s,t,-u),(-s,-t,u)])
    n=len(edges)+3
    assert n==3*k+2 and len(set(f))==len(f)==8*k+2
    return n,f,edges

def scramble(n,f,rng):
    labels=list(range(1,n+1))
    rng.shuffle(labels)
    subst=[None]+[v*rng.choice((-1,1)) for v in labels]
    out=[]
    for row in f:
        c=[subst[abs(v)]*(1 if v>0 else -1) for v in row]
        rng.shuffle(c)
        out.append(tuple(c))
    rng.shuffle(out)
    return out,subst

def dimacs(n,f):
    return f'p cnf {n} {len(f)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in f)

def baseline(k,sign=1,cap=None):
    n,f,_=make(k)
    p=Probe(n,f,'global')
    result=p.check(sign,k if cap is None else cap,True)
    if result is None:return None,p.trials
    assert len(result)==1
    j,tr=result[0]
    assert (j,f[j-1])==(len(f)-int(sign==1),(2,3,-1) if sign==1 else (-2,-3,1))
    d=Checker(n,f).proof([-sign,-sign*2,-sign*3],tr)
    assert len(tr)==p.trials
    return d,p.trials

def balanced(k,sign=1,save=False):
    """Build a split tree for the canonical chain only.
    Segment [lo,hi) has prescribed endpoint bits left and right.
    Exactly one half is odd after splitting their connector.
    """
    n,f,_=make(k)
    trace=[]
    def visit(lo,hi,left,right):
        assert left^right^int(lo==0)
        if hi-lo==1:
            # One matching edge, whose sibling is forced by either endpoint.
            trace.extend([2*k+3+lo,0,0])
            return
        mid=(lo+hi)//2
        trace.append(3+2*mid)
        for v in (1,0):
            if left^v^int(lo==0):visit(lo,mid,left,v)
            else:visit(mid,hi,v,right)
    v=int(sign<0)
    visit(0,k,v,v)
    d=Checker(n,f).proof([-sign,-sign*2,-sign*3],trace)
    return (d,trace) if save else (d,len(trace))

def shuffle_matching(k,rng):
    v=list(range(2*k))
    rng.shuffle(v)
    return list(zip(v[::2],v[1::2]))

if __name__=='__main__':
    for k in [1,2,3,4,5,8,10,12]:
        print(k,baseline(k),balanced(k))
