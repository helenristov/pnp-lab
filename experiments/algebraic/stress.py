"""Independent exact check by binary splits and unit propagation.
The proof checker counts leaves. A closed leaf has a falsified clause.
At a model leaf all clauses have a true literal, so all free bits count.
"""
from random import Random


def triples():
    return [(i,j,i^j) for i in range(1,32) for j in range(i+1,32) if j < i^j]


def make(seed):
    rng=Random(seed)
    return [tuple(v if rng.getrandbits(1) else -v for v in c) for c in triples()]


def exact(n,f):
    leaves = 0
    nodes = 0
    def visit(f, key, live):
        nonlocal leaves,nodes
        nodes+=1
        while f:
            c=min(f,key=len)
            if not c:
                leaves+=1
                return 0,None
            if len(c)>1:
                occ=[0]*(n+1)
                for row in f:
                    for v in row:
                        occ[abs(v)]+=4 if len(row)==2 else 1
                x=occ.index(max(occ))
                a,ka=visit([(x,)]+f,key,live)
                b,kb=visit([(-x,)]+f,key,live)
                return a+b, ka if a else kb
            x=c[0]
            flag=1<<(abs(x)-1)
            assert live & flag
            if x>0:
                key |= flag
            live ^= flag
            f=[tuple(y for y in row if y!=-x) if -x in row else row
               for row in f if x not in row]
        leaves+=1
        return 1<<live.bit_count(),key
    count,key=visit(list(f),0,(1<<n)-1)
    return count,key,leaves


def pair():
    a=make(7)
    b=a.copy()
    assert b[2] == (-1,6,7)
    b[2]=(1,6,7)
    return a,b


def split(n,f,r,d=3):
    """Try every setting of the first r original dials, then degree d.
    Count a branch only if it is contradictory or all remaining dials
    are forced by equations and the resulting key passes the input.
    """
    from algebraic_lock import closure, linear_readout, verify
    if not (0<=r<=n-d):
        raise ValueError("Choose at most n-d dials to fix")
    left=n-r
    outcomes=[]
    for prefix in range(1<<r):
        reduced=[]
        for c in f:
            if any(abs(l)<=r and ((prefix>>(abs(l)-1))&1)==(l>0) for l in c):
                continue
            reduced.append(tuple(l-r if l>0 else l+r for l in c if abs(l)>r))
        B=closure(left,reduced,d)
        if 0 in B:
            outcomes.append(('UNSAT',None))
        elif all(j in B for j in range(1,left+1)):
            key=prefix | ((((1<<left)-1)^linear_readout(B,left))<<r)
            if not verify(f,key):
                raise RuntimeError('Full rank did not yield a valid assignment')
            outcomes.append(('UNIQUE',key))
        else:
            outcomes.append(('UNKNOWN',None))
    return outcomes


def tree(n,f,max_depth=5):
    """Recursively split only if degree 3 does not settle the current prefix."""
    from algebraic_lock import closure, linear_readout, verify, text_bits
    answers=[]
    def visit(r,prefix):
        reduced=[]
        for c in f:
            if any(abs(l)<=r and ((prefix>>(abs(l)-1))&1)==(l>0) for l in c):
                continue
            reduced.append(tuple(l-r if l>0 else l+r for l in c if abs(l)>r))
        B=closure(n-r,reduced,3)
        label=text_bits(prefix,r) if r else ''
        if 0 in B:
            answers.append((label,'UNSAT',None))
        elif all(j in B for j in range(1,n-r+1)):
            key=prefix | ((((1<<(n-r))-1)^linear_readout(B,n-r))<<r)
            if not verify(f,key):
                raise RuntimeError('invalid key')
            answers.append((label,'UNIQUE',text_bits(key,n)))
        elif r>=max_depth:
            answers.append((label,'UNKNOWN',None))
        else:
            visit(r+1,prefix)
            visit(r+1,prefix | (1<<r))
    visit(0,0)
    return answers
