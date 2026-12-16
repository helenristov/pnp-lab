"""Note 18. Bit i of an integer is x_(i+1). All arithmetic is over GF(2).
A guessed odd core is a shortcut for SAT keys only. Failure always returns OPEN.
"""
from itertools import combinations
from collections import Counter
def variables(c):return tuple(abs(v) for v in c)
def bit(j):return 1<<(abs(j)-1)
def valid(f,x):return all(any(bool(x&bit(v))==(v>0) for v in c) for c in f)
def rows(f):
    for c in f:
        assert len(c)==3 and len(set(variables(c)))==3
        yield sum(bit(v) for v in c),1^(sum(v<0 for v in c)&1)
def exceptions(f,x):
    # Checked against direct literal counts in audit.py.
    return sum((((a&x).bit_count()&1)^b)<<i for i,(a,b) in enumerate(rows(f)))
def vector(s):return int(s[::-1],2)
def pattern(x,n):return format(x,'0%db'%n)[::-1]
def basis(vec):
    p={}
    for a in vec:
        while a:
            i=a.bit_length()-1
            if i not in p:p[i]=a;break
            a^=p[i]
    return list(p.values())
def rank(seq):return len(basis(seq))
def matching(n,f):
    """Disjoint candidate rows. Unsigned incidence only, no tie-breaking by names.
    Freeze the initial degrees. In parallel take every row strictly lighter
    than all its neighbours, then remove those rows, their neighbours and all tied local minima.
    """
    triples=[variables(c) for c in f]
    degree=Counter(i for a in triples for i in a)
    wt=[tuple(sorted(degree[j] for j in a)) for a in triples]
    score=[(sum(v),)+v for v in wt]
    alive=list(range(len(f)));ans=set()
    while alive:
        best={};at={}
        for j in alive:
            for v in triples[j]:
                if v not in best or score[j]<best[v]:
                    best[v]=score[j];at[v]=j
                elif best[v]==score[j]:at[v]=None
        block=[j for j in alive if all(at[v]==j for v in triples[j])]
        tied={j for j in alive if any(at[v] is None and score[j]==best[v] for v in triples[j])}
        assert block or tied
        ans.update(block)
        gone={v for j in block for v in triples[j]}
        assert len(gone)==3*len(block)
        alive=[j for j in alive if j not in tied and gone.isdisjoint(triples[j])]
    return ans
def core(n,f,drop):
    """Gaussian elimination on the retained odd rows. Returns rank and either
    None or (one solution, linear basis for all its differences)."""
    P={};consistent=True
    for j,(a,b) in enumerate(rows(f)):
        if j in drop:continue
        while a:
            i=a.bit_length()-1
            if i not in P:P[i]=(a,b);break
            v,t=P[i];a^=v;b^=t
        else:
            if b:consistent=False
    if not consistent:return len(P),None
    piv=sorted(P)
    def back(x,homogeneous):
        for i in piv:
            a,b=P[i]
            if ((a&x).bit_count()&1)^(0 if homogeneous else b):x|=1<<i
        return x
    return len(P),(back(0,False),[back(1<<i,True) for i in range(n) if i not in P])
def solve(n,f,cap,drop=None):
    if drop is None:drop=matching(n,f)
    r,z=core(n,f,drop)
    ans=dict(mask=len(drop),rank=r,free=n-r,consistent=int(z is not None),tries=0,verdict='OPEN',key='',weight='')
    if z is None:return ans
    x,v=z
    # Also try the canonical representative if the space exceeds the budget.
    for k in range(1<<len(v) if len(v)<=cap else 1):
        if k:x^=v[(k&-k).bit_length()-1]
        ans['tries']+=1
        if valid(f,x):
            e=exceptions(f,x)
            assert all(i in drop for i in range(len(f)) if (e>>i)&1)
            ans.update(verdict='SAT',key=pattern(x,n),weight=e.bit_count())
            break
    return ans
if __name__=='__main__':
    import sys,json
    from pathlib import Path
    src=Path(sys.argv[1]).read_bytes()
    lines=[l.split() for l in src.decode().splitlines() if l.split() and not l.startswith("c")]
    p,k,n,m=lines.pop(0);n=int(n)
    assert p=='p' and k=='cnf' and len(lines)==int(m) and all(len(c)==4 and c[-1]=='0' for c in lines)
    f=[tuple(map(int,c[:-1])) for c in lines]
    assert all(1<=abs(x)<=n for c in f for x in c)
    print(json.dumps(solve(n,f,(len(src)*8).bit_length()-1),indent=2))
