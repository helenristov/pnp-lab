"""Fixed-budget attempts at finding any key of a CNF with at most 3 literals per clause.

The algebra and branch code use the flip m=1+x internally. Every input, prefix
and returned key is in the original x coordinates. Dial 1 is printed first.
"""
from dataclasses import dataclass
from itertools import combinations, product
from algebraic_lock import (closure, insert, layout, read_cnf, text_bits, verify)


def validate(n, formula):
    if n < 0 or any(len(c)>3 or len(set(map(abs,c)))!=len(c)
                    or any(not 1<=abs(v)<=n for v in c) for c in formula):
        raise ValueError("Use at most three distinct nonzero dials in each clause.")
    return n, formula


def restrict(n, formula, fixed):
    """Drop satisfied clauses, erase falsified literals and compact labels."""
    other = [v for v in range(1,n+1) if v not in fixed]
    ix = {v:i+1 for i,v in enumerate(other)}
    f = [tuple(ix[abs(v)] if v>0 else -ix[abs(v)]
               for v in c if abs(v) in ix)
         for c in formula if not any(fixed.get(abs(v))==(v>0) for v in c)]
    return other, f


def restore(fixed, other, key):
    return (sum(b<<(i-1) for i,b in fixed.items()) |
            sum(((key>>j)&1)<<(i-1) for j,i in enumerate(other)))


def direct(basis,n,bias):
    """Set free original bits to bias, then recover pivot bits."""
    z = 1
    for j in range(1,n+1):
        bit = (basis[j]&z).bit_count()%2 if j in basis else 1-bias
        z |= bit<<j
    return ((1<<n)-1)^(z>>1)


def greedy(basis,n,bias):
    """Fix bit values in index order, keeping the relaxed moments consistent.
    Return the prefix reached, in original coordinates. Never infer UNSAT here.
    """
    work = basis.copy()
    prefix = ''
    for mapping in layout(n,3)[3]:
        for value in (bias,1-bias):
            trial=work.copy()
            for j,k in enumerate(mapping):
                insert(trial,(1<<k) ^ ((1-value)<<j))
                if 0 in trial:
                    break
            if 0 not in trial:
                work=trial
                prefix+=str(value)
                break
        else:
            break
    return prefix


@dataclass
class Branch:
    status: str
    key: int | None
    linear_rank: int | None


def branch(n,formula,fixed,strict=False):
    """A strict pass requires every remaining bit forced or a contradiction."""
    other,f=restrict(n,formula,fixed)
    k=len(other)
    B=closure(k,f,3)
    if 0 in B:
        return Branch("contradiction",None,None)
    rank=sum(i in B for i in range(1,k+1))
    def success(key,label):
        full=restore(fixed,other,key)
        if not verify(formula,full):
            raise AssertionError("failed key verification")
        return Branch(label,full,rank)
    if rank==k:
        key=direct(B,k,0)
        if verify(f,key):
            return success(key,'forced')
        # Defensive guard. At closure, a full set of inconsistent units
        # would already yield constant 1. Do not infer UNSAT from a bad key.
    if not strict:
        for bias in (0,1):
            key=direct(B,k,bias)
            if verify(f,key):
                return success(key,'direct')
        for bias in (0,1):
            bits=greedy(B,k,bias)
            if len(bits)==k:
                key=int(bits[::-1] or "0",2)
                if verify(f,key):
                    return success(key,'greedy')
    return Branch("unknown",None,rank)


def panel(n,f,pivots,strict=False):
    if len(set(pivots))!=len(pivots) or any(not 1<=i<=n for i in pivots):
        raise ValueError("Choose distinct dial numbers from 1 through n")
    return [(''.join(map(str,bits)),branch(n,f,dict(zip(pivots,bits)),strict))
            for bits in product((0,1),repeat=len(pivots))]


def probe(n,f,budget=3):
    """Search all groups of up to budget dials, smaller sizes first.
    Return a checked key, a refutation, or a safe forced setting and repeat.
    Stop with UNKNOWN if all these attempts stall.
    """
    validate(n,f)
    if budget<0:
        raise ValueError('Choose a nonnegative budget')
    fixed={}
    panels=branches=0
    while True:
        free=[j for j in range(1,n+1) if j not in fixed]
        step=None
        for k in range(min(len(free),budget)+1):
            for piv in combinations(free,k):
                panels+=1
                live=[]
                for bits in product((0,1),repeat=k):
                    branches+=1
                    r=branch(n,f,{**fixed,**dict(zip(piv,bits))})
                    if r.key is not None:
                        return 'SAT',r.key,panels,branches,fixed
                    if r.status!='contradiction':
                        live.append(bits)
                if not live:
                    return 'UNSAT',None,panels,branches,fixed
                for j,v in enumerate(piv):
                    if len({bits[j] for bits in live})==1:
                        step=(v,live[0][j])
                        break
                if step:
                    break
            if step:
                break
        if not step:
            return 'UNKNOWN',None,panels,branches,fixed
        fixed[step[0]]=step[1]


def show_key(k,n):
    return text_bits(k,n) if k is not None and n else ''


if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--panel',type=int,nargs='+',metavar='INDEX')
    p.add_argument('--strict',action='store_true',help='For a single panel, require full linear rank or contradiction')
    p.add_argument('--budget',type=int,default=3)
    args=p.parse_args()
    n,f=validate(*read_cnf(args.file))
    if args.panel:
        for bits,r in panel(n,f,args.panel,args.strict):
            print(bits,r.status,show_key(r.key,n))
    else:
        status,key,panels,branches,fixed=probe(n,f,args.budget)
        print(status,show_key(key,n),'groups',panels,'branches',branches,'forced',fixed)
