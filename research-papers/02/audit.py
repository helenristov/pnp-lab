"""Reproducible tests for the LockLab Projective 3-SAT working paper.
Run with Python 3.10+ from this directory. No third-party packages.
Optional --repo points to a trusted checkout's experiments/safe-dial.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys
import geometric_check as seed31
import hand_seed as seed63
if not __debug__:
    raise RuntimeError("Run without -O")

def truth(c,row):
    return any(((row>>(abs(x)-1))&1)==(x>0) for x in c)

def normalize(n,raw):
    """One distinct-variable triple per input clause, keeping indexed duplicates."""
    a,b,c=n+1,n+2,n+3
    out=[tuple(-v if mask>>i&1 else v for i,v in enumerate((a,b,c)))
         for mask in range(1,8)]
    for r in raw:
        assert len(r)<=3 and all(0<abs(x)<=n for x in r)
        r=tuple(dict.fromkeys(r))
        if any(-x in r for x in r):
            out.append((-a,b,c))
        else:
            out.append(r+(a,b,c)[:3-len(r)])
    for x in range(1,n+1):
        out.extend([(x,-a,b),(x,-b,c),(x,-c,a)])
    occ=Counter(abs(x) for row in out for x in row)
    assert len(out)==len(raw)+3*n+7 and len(occ)==n+3 and min(occ.values())>=3
    assert all(len(set(map(abs,row)))==len(row)==3 for row in out)
    return out

def check_source():
    n=3
    clauses=[c for w in range(4) for c in product((1,-1,2,-2,3,-3),repeat=w)]
    assert len(clauses)==259
    def profile(c):
        return sum(1<<a for a in range(8) if truth(c,a))
    before={c:profile(c) for c in clauses}
    after={c:profile(normalize(n,[c])[7]) for c in clauses}
    base=normalize(n,[])
    assert all([t for t in range(8) if all(truth(c,a+(t<<n)) for c in base)]==[0]
               for a in range(8))
    total=0
    for k in range(3):
        for f in product(clauses,repeat=k):
            x=y=255
            for c in f:
                x&=before[c]
                y&=after[c]
            assert x==y
            total+=1
    assert total==67341
    for f,expect in [([],1),([()],0)]:
        assert sum(all(truth(c,a) for c in normalize(0,f)) for a in range(8))==expect
    assert sum(truth((1,2),a) for a in range(4))==3
    assert sum(truth((1,2,3),a) and truth((1,2,-3),a) for a in range(8))==6
    print("Source normalization:",total,"ordered formulas,",8*total,
          "assignment comparisons by truth masks; zero-variable boundary cases pass")

def signed31():
    return {key:tuple(-x if int(d)&(1<<i) else x for i,x in enumerate(key))
            for key,d in zip(seed31.LINES,seed31.SIGN)}

def slot(k,i):
    z=f'{0:0{k}b}'
    f=f'{i:0{k}b}'
    return tuple(int(s,2) for s in ('001'+f+z,'010'+z+f,'011'+f+f))

def verify_structure(src,seed,b,expected=None,normalized=False):
    # Low subspace dimension b=4 (original) or 5 (hand proof).
    m=len(src)
    by_var=defaultdict(list)
    for i,row in enumerate(src):
        assert len(set(map(abs,row)))==len(row)==3
        for j,x in enumerate(row):
            by_var[abs(x)].append((i,j))
    spare=[x for x,v in by_var.items() if len(v)==2]
    if normalized:
        assert not spare and min(map(len,by_var.values()))>=3
    k=(b+1)//2
    while 1<<k < m+len(spare):
        k+=1
    d=1<<(2*k+2)
    N=2*d-1
    B=1<<b
    active={}
    groups={}
    for j,x in enumerate(spare,m):
        by_var[x].append((j,0))
    for x,v in by_var.items():
        groups[x]=[slot(k,i)[j] for i,j in v]
        for p in groups[x]:
            assert B<=p<d and p not in active
            active[p]=x
    assert len(active)==3*m+len(spare)
    internal={tuple(sorted((p,q,p^q))) for p,q in combinations(active,2) if p^q in active}
    assert internal=={slot(k,i) for i in range(m)}
    code={}
    def put(c):
        c=tuple(sorted(c,key=abs))
        i,j,h=row=tuple(map(abs,c))
        assert 0<i<j<h<=N and i^j==h and row not in code
        code[row]=c
    # Only one copy of the shared block, independently of the repo's duplicate handling.
    for row,c in seed.items():
        if row[-1]<B:
            put(c)
        else:
            for high in range(d,N+1,B):
                put((x//abs(x))*(high+abs(x)-B if abs(x)>=B else abs(x)) for x in c)
    shared=(B-1)*(B-2)//6
    assert len(code)==shared+(len(seed)-shared)*(d//B)
    for h in range(B,d):
        if h not in active:
            assert d//B!=(d^h)//B
            put((-h,d,d^h))
    if normalized:
        # Fill every missing force before programming the occurrence triples.
        template=code.copy()
        for h in active:
            row=(h,d,d^h)
            assert row not in template
            template[row]=(-h,d,d^h)
        # The baseline encodes no source information. In particular it cannot
        # depend on which points were marked active in this invocation.
        assert len(template)==shared+(len(seed)-shared)*(d//B)+d-B
        assert all(template[(h,d,d^h)]==(-h,d,d^h) for h in range(B,d))
    before=len(code)
    for i,c in enumerate(src):
        put((x//abs(x))*v for x,v in zip(c,slot(k,i)))
    cycle_count=0
    for vertices in groups.values():
        if len(vertices)==1:
            continue
        assert len(vertices)>=3
        for i,q in enumerate(vertices):
            p=vertices[i-1]
            assert p^q not in active
            put((-p,q,p^q))
            cycle_count+=1
    if normalized:
        assert cycle_count==3*m
        different=sum(any(x>0 for x in c) for c in list(code.values())[before:])
        assert different<=4*m and different+len(active)<=7*m
        edits=0
        for line in code.keys() | template.keys():
            default=tuple(-v for v in line)
            edits+=code.get(line,default)!=template.get(line,default)
        assert edits==different+3*m and 8*edits**2<=49*(N+1)
    if expected is not None:
        assert (N,code,active,k)==expected
    if k<=3:
        total=0
        for row in seed63.lines(N):
            if row not in code:
                assert any(v not in active for v in row)
            total+=1
        assert total==N*(N-1)//6
    return N,code,active,k

def cases():
    # Slot counts 0, 1, 4, 5, 8, 9, 16, 17 include both sides of dimension changes.
    for m in [0,1,4,8,9,16,17]:
        yield [(1,-2,3)]*m,False
    yield [(1,2,3),(-1,2,-3)],False
    yield [(1,9,-12),(-9,2,8),(2,1,9)],False
    for n,f in [(0,[]),(0,[()]),(1,[(1,),(-1,)]),(2,[(1,2)]),
                (3,[]),(3,[(1,-1,2)]),(3,[(1,1,1)]),(3,[(-2,1,3)]),(3,[()])]:
        yield normalize(n,f),True

def load_repo(path):
    # Optional comparison only. Import code from your own trusted checkout.
    files={"geometry.py":"53961723fce451281e14596c87da769d29f7e1922c186bf72f4722bb964ea196",
           "algebraic_lock.py":"a8f3e2c5d5645868726a985c52b19ce7000cb37d7c002662e33284da3ddf56ac",
           "instances/S.cnf":"fada55d7ec01c83e52b5bbfae44114f155030c102444cc7a77d652cefa91c9b1"}
    for fn,h in files.items():
        assert sha256((path/fn).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h, fn
    sys.path.insert(0,str(path.resolve()))
    import geometry as g
    assert list(signed31().values())==g.zero_seed()
    return g

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path)
    p.add_argument('--note-text',type=Path,help='optional pdftotext -layout output for Note 03')
    args=p.parse_args()
    seed31.main()
    if args.note_text:
        import re
        assert ''.join(re.findall(r'(?m)^\s*([1-7]{50,})\s*$',args.note_text.read_text()))==seed31.SIGN
        print("All 155 printed digits match Note 03")
    code63=seed63.main()
    check_source()
    g=load_repo(args.repo) if args.repo else None
    tests=list(cases())
    for src,normalized in tests:
        verify_structure(src,signed31(),4,g.build(src) if g else None,normalized)
        verify_structure(src,code63,5,None,normalized)
    print("Structural tests:",len(tests),"cases per seed,",2*len(tests),"total")
    if g:
        print("Repo: 155 signed seed clauses and all",len(tests),"original-encoder builds match")
    print("PASS")

if __name__=="__main__":
    main()
