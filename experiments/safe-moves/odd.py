"""One-sided SAT witness search. Try a linear system and at most two syndrome errors.
Input to solve() is just n and CNF. Inconsistency of the stronger system means OPEN.
"""
from random import Random
from collections import Counter
from itertools import product
from engine import ROOT, archive, sha256, dimacs, save
from cnf import satisfies, validate, read
from growth import series, stock
from budget import extra
import argparse


def solve(n, f):
    validate(n,f)
    # Row i has coefficients A_i and requested odd parity b_i.
    # Track dependencies in coordinates of the selected independent rows.
    pivots={}
    primary=[]
    rhs=0
    diag=0
    checks=[]  # each (nonbasis row, combination of independent rows)
    for i,c in enumerate(f):
        a=sum(1<<(abs(v)-1) for v in c)
        b=1 ^ (sum(v<0 for v in c)&1)
        mask=0
        while a:
            j=a.bit_length()-1
            if j not in pivots:
                k=len(primary)
                primary.append(i)
                rhs |= b<<k
                pivots[j]=a,mask^(1<<k)
                break
            u,z=pivots[j]
            a^=u
            mask^=z
        if not a:
            diag|=(b^((mask&rhs).bit_count()&1))<<len(checks)
            checks.append((i,mask))
    base=dict(rank=len(primary),distance_test='over2',errors='',key='',answer='OPEN')
    # These columns encode the effect of flipping any single requested parity.
    if diag:
        columns=[0]*len(f)
        for r,(i,h) in enumerate(checks):
            bit=1<<r
            columns[i]=bit
            while h:
                k=(h&-h).bit_length()-1
                columns[primary[k]] |= bit
                h&=h-1
        lookup={v:i for i,v in enumerate(columns)}
        if diag in lookup:errors=[lookup[diag]]
        else:
            for i,v in enumerate(columns):
                j=lookup.get(diag^v)
                if j is not None:
                    assert i!=j
                    errors=[i,j]
                    break
            else:return base
    else:errors=[]
    # Take just one minimum discrepancy pattern, and fix free dials to zero.
    # If this representative fails, other solutions may still work.
    reject=set(errors)
    for k,i in enumerate(primary):
        if i in reject:rhs^=1<<k
    value=0
    for j,(a,h) in sorted(pivots.items()):
        if ((a&value).bit_count()+(h&rhs).bit_count())&1:value|=1<<j
    bits=[0]+[(value>>i)&1 for i in range(n)]
    disagreements={i for i,c in enumerate(f)
                  if sum(bits[abs(v)]==int(v>0) for v in c)%2==0}
    assert disagreements==reject
    base.update(distance_test=str(len(errors)),errors=' '.join(str(i+1) for i in sorted(errors)))
    if satisfies(f,bits):
        base.update(key=''.join(map(str,bits[1:])),answer='SAT')
    return base


def plant(n,seed):
    """Raw independent rows from the existence proof before any cycle deletions."""
    gen=Random(seed)
    f=[]
    for i in range(1,n+1):
        others=[v for v in range(1,n+1) if v!=i]
        for a in range(16):
            j,k=gen.sample(others,2)
            f.append((i,-j,-k) if a<8 else (-i,j,-k))
    for _ in range(20*n):
        c=gen.sample(range(1,n+1),3)
        t=gen.randrange(4)
        f.append(tuple(x if t==3 or j==t else -x for j,x in enumerate(c)))
    gen.shuffle(f)
    mask=[0]+[gen.choice([-1,1]) for _ in range(n)]
    order=gen.sample(range(1,n+1),n)
    key=[0]*(n+1)
    for i,x in enumerate(order,1):key[x]=int(mask[i]==1)
    for flips in range(4):
        if flips:
            # Change a clause from one or three true literals to exactly two.
            j=flips-1
            c=list(f[j])
            h=next((i for i,l in enumerate(c) if l<0),0)
            c[h]=-c[h]
            f[j]=tuple(c)
        g=[tuple(order[abs(v)-1]*mask[abs(v)]*(1 if v>0 else -1) for v in c) for c in f]
        assert satisfies(g,key)
        yield flips,g,''.join(map(str,key[1:]))


def audit():
    """All subsets of the 8 distinct triples, and random small formulas."""
    gen=Random(4717)
    problems=[]
    for mask in range(256):
        problems.append((3,[tuple(-(j+1) if (v>>j)&1 else j+1 for j in range(3))
                            for v in range(8) if (mask>>v)&1]))
    for _ in range(500):
        n=gen.randrange(3,8)
        problems.append((n,[tuple(i*gen.choice((1,-1)) for i in gen.sample(range(1,n+1),3))
                             for _ in range(gen.randrange(1,25))]))
    for n,f in problems:
        d=min(sum((sum(bits[abs(v)-1]==int(v>0) for v in c)+1)%2 for c in f)
              for bits in product((0,1),repeat=n))
        a=solve(n,f)
        assert a['distance_test']==(str(d) if d<=2 else 'over2')
        if a['answer']=='SAT':assert satisfies(f,[0]+list(map(int,a['key'])))
        if d==0:assert a['answer']=='SAT'
    print('Syndrome exhaustive checks',len(problems),flush=True)


def run(out):
    audit()
    rows=[]
    def test(bench,case,n,f,k='',key='',u=None,expect=None):
        a=solve(n,f)
        baseline=''
        splits=''
        if u:
            choice=u.solve(n,f)
            baseline=choice['status']
            assert baseline=='SAT' and satisfies(f,[0]+list(map(int,choice['key'])))
            splits=choice['work']['splits']
        if expect=='UNSAT':assert a['answer']=='OPEN'
        rows.append(dict(group=bench,case=case,n=n,m=len(f),sha256=sha256(dimacs(n,f)).hexdigest(),
                         planted_changes=k,planted_key=key,unified=baseline,splits=splits,**a))
    for name,family,n,f,lab,old in archive():test(family,name,n,f,expect=lab)
    for seed,n,f in series():test('fresh',seed,n,f)
    for seed,n,f in extra():test('extra',seed,n,f)
    u=stock()
    for n in (32,64,96,128,256,512):
        for rep in range(4):
            seed=23000000+100*n+rep
            for j,f,key in plant(n,seed):
                test('planted',seed,n,f,j,key,u if n<=128 else None)
    save(out/'odd.csv',rows)
    counts=[]
    for name,k in dict.fromkeys((r['group'],r['planted_changes']) for r in rows):
        g=[r for r in rows if r['group']==name and r['planted_changes']==k]
        cnt=Counter(a['distance_test'] for a in g)
        v=dict(group=name,planted_changes=k,inputs=len(g),odd=cnt['0'],one=cnt['1'],two=cnt['2'],
               over2=cnt['over2'],sat=sum(r['answer']=='SAT' for r in g),
               full_rank=sum(r['rank']==r['n'] for r in g),unified_sat=sum(r['unified']=='SAT' for r in g))
        counts.append(v)
        print(v,flush=True)
    save(out/'odd_summary.csv',counts)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('formula',nargs='?')
    p.add_argument('--out',type=type(ROOT),default=ROOT/'rerun')
    args=p.parse_args()
    if args.formula:print(solve(*read(args.formula)))
    else:
        args.out.mkdir(parents=True,exist_ok=True)
        run(args.out)
