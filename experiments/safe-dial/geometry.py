"""Encode distinct-variable 3-SAT into one signed clause per binary projective line.

No source solution is needed. The only key used by the construction belongs
to a fixed, public 31-point gadget, validated independently in selftest().
Total output is O(m^4) clauses. Prefer small inputs.
"""
from itertools import product
from collections import defaultdict
from pathlib import Path
from algebraic_lock import read_cnf, verify

SEED=Path(__file__).resolve().parent/'instances/S.cnf'
SEED_BITS='0110000011001111000010111001101'


def lines(N):
    """Sorted line triples on nonzero vectors in a binary vector space."""
    for i in range(1,N+1):
        for j in range(i+1,N+1):
            h=i^j
            if j<h:yield i,j,h


def zero_seed():
    n,f=read_cnf(SEED)
    assert n==31 and [tuple(map(abs,c)) for c in f]==list(lines(31))
    assert verify(f,int(SEED_BITS[::-1],2))
    return [tuple(-x if SEED_BITS[abs(x)-1]=='1' else x for x in c) for c in f]


def build(source):
    """Return (N, exceptional line signs, active occurrence -> source variable, k).
    Unspecified lines have three negatives. Unused input variables are omitted.
    """
    src=list(source)
    if any(len(c)!=3 or len(set(map(abs,c)))!=3 or 0 in c for c in src):
        raise ValueError('The encoding takes three distinct variables per clause.')
    occ=defaultdict(list)
    for i,c in enumerate(src):
        for j,l in enumerate(c):
            occ[abs(l)].append((i,j))
    slots=len(src)+sum(len(row)==2 for row in occ.values())
    k=max(2,(max(1,slots)-1).bit_length())
    marker=1<<(2*k+2)
    N=2*marker-1
    def abc(i):
        return ((1<<(2*k))+(i<<k), (2<<(2*k))+i, (3<<(2*k))+(i<<k)+i)
    code={}
    def assign(c):
        c=tuple(sorted(c,key=abs))
        line=tuple(map(abs,c))
        if not (0<line[0]<line[1]<line[2]<=N and line[0]^line[1]==line[2]):
            raise AssertionError('Not a projective line')
        if line in code and code[line]!=c:
            raise AssertionError('Conflicting signs')
        code[line]=c
    active={}
    copies=defaultdict(list)
    for i,c in enumerate(src):
        clause=[]
        for p,l in zip(abc(i),c):
            active[p]=abs(l)
            copies[abs(l)].append(p)
            clause.append(p if l>0 else -p)
        assign(clause)
    next_slot=len(src)
    for var,row in copies.items():
        if len(row)==2:
            p=abc(next_slot)[0]
            next_slot+=1
            active[p]=var
            row.append(p)
    assert next_slot==slots
    for row in copies.values():
        if len(row)<2:continue
        for p,q in zip(row,row[1:]+row[:1]):
            assert p^q not in active
            assign((-p,q,p^q))
    # The 15 low points are shared identically by every 31-point gadget.
    seed=zero_seed()
    for u in range(marker,N+1,16):
        def ren(v):
            return (1 if v>0 else -1)*((u if abs(v)&16 else 0) ^ (abs(v)&15))
        for c in seed:assign(tuple(map(ren,c)))
    for p in range(16,marker):
        if p not in active:assign((-p,marker,marker^p))
    return N,code,active,k


def all_clauses(N,code):
    for c in lines(N):
        yield code.get(c,tuple(-a for a in c))


def extend(active,key):
    """Extend a source assignment. Every inactive dial is zero."""
    return sum(((key>>(v-1))&1)<<(p-1) for p,v in active.items())


def decode(active,full):
    """Recover an assignment to the occurring variables. Check copy agreement."""
    values={}
    for p,v in active.items():
        b=(full>>(p-1))&1
        if v in values and values[v]!=b:raise ValueError('Disagreeing copies')
        values[v]=b
    return sum(b<<(v-1) for v,b in values.items())


def project(clause,active):
    """Substitute inactive bits by 0 and copies by original variables."""
    terms=set()
    for v in clause:
        if abs(v) not in active:
            if v<0:return None
            continue
        a=active[abs(v)]*(1 if v>0 else -1)
        if -a in terms:return None
        terms.add(a)
    return tuple(sorted(terms,key=abs))


def selftest():
    from check import count_models
    from collections import Counter
    import json
    assert count_models(31,zero_seed())==1 and verify(zero_seed(),0)
    tests={}
    cases={
        'one':[(1,-2,3)],
        'twice':[(1,2,-3),(-3,1,-2)],
        'mixed':[(1,2,-3),(-1,4,5),(2,4,3),(-4,6,1)],
        'seven':[tuple(s*i for i,s in enumerate(a,1)) for a in list(product([1,-1],repeat=3))[:-1]],
        'eight':[tuple(s*i for i,s in enumerate(a,1)) for a in product([1,-1],repeat=3)]
    }
    for name,src in cases.items():
        N,code,active,k=build(src)
        m=N*(N-1)//6
        n=max(active.values())
        projected=Counter()
        total=0
        for c in all_clauses(N,code):
            total+=1
            image=project(c,active)
            if image is not None:projected[image]+=1
        assert total==m
        assert projected==Counter(tuple(sorted(c,key=abs)) for c in src)
        # For every assignment, evaluate the complete encoded instance and
        # compare with the source, then verify the decoder.
        count=0
        for key in range(1<<n):
            full=extend(active,key)
            assert decode(active,full)==key
            ok=verify(src,key)
            assert ok==verify(all_clauses(N,code),full)
            count+=ok
        tests[name]=dict(source_clauses=len(src),N=N,clauses=m,active=len(active),
                         assignments_checked=1<<n,solutions=count)
    print(tests)
    Path('results').mkdir(exist_ok=True)
    Path('results/geometry.json').write_text(json.dumps(tests,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',nargs='?',help='DIMACS formula to encode, or omit to run tests')
    p.add_argument('destination',nargs='?',help='Output DIMACS, uses exclusive creation')
    args=p.parse_args()
    if args.source is None:
        selftest()
    else:
        if not args.destination:p.error('Please specify an output filename')
        n0,src=read_cnf(args.source)
        if any(abs(l)>n0 for c in src for l in c):p.error('Invalid header')
        N,code,active,k=build(src)
        m=N*(N-1)//6
        with open(args.destination,'x') as out:
            for p,v in active.items():out.write(f'c copy {p} of {v}\n')
            out.write(f'p cnf {N} {m}\n')
            for c in all_clauses(N,code):out.write(' '.join(map(str,c))+' 0\n')
        print(N,'dials,',m,'clauses')
