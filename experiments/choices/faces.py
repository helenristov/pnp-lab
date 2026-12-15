"""Check a strict 3-CNF construction by explicit two-dimensional faces.

A checker inspects all four complete keys for each pair. The supplied source
witness is used only to construct certificates. No SAT algorithm is given it.
"""
from itertools import product, combinations
from hashlib import sha256
from pathlib import Path
import argparse,sys
from choices import dimacs, satisfies, solve, validate
from study import table, budget

CORNERS=list(product(range(2),repeat=2))
ROOT=Path(__file__).resolve().parent


def build(n,source,b):
    validate(n,source)
    assert b>=1 and source and all(len(c)==3 for c in source)
    assert set(abs(x) for c in source for x in c)==set(range(1,n+1))
    f,owner,blocks=[],{},{}
    count=2*b
    for i,j in product(range(1,b+1),repeat=2):
        for a,d in CORNERS:
            block=(i,j,a,d)
            start=count
            count+=n
            gadgets=[]
            g=i if not a else -i
            h=b+j if not d else -b-j
            for c in source:
                p,q,r=[(1 if x>0 else -1)*(start+abs(x)) for x in c]
                u,v=count+1,count+2
                count+=2
                gadgets.append((g,p,u,q,v,r,h))
                f.extend([(g,p,u),(-u,q,v),(-v,r,h)])
            for k in range(start+1,count+1):
                owner[k]=block
            blocks[block]=(start,gadgets)
    assert count==2*b+b*b*(4*n+8*len(source)) and len(f)==12*b*b*len(source)
    return count,f,owner,blocks


def face(b,total,owner,blocks,source_key,pair):
    # None on the two free axes. All remaining values are common to four keys.
    axes=set(pair)
    colors={owner[i][2:] for i in pair if i in owner}
    if len(colors)==1:
        a,d=next(iter(colors))
        s,t=a^1,d^1
    else:
        s,t=next(x for x in CORNERS if x not in colors)
    x=[None]+[s]*b+[t]*b+[None]*(total-2*b)
    for i in axes:
        x[i]=None

    def holds(l):
        return x[abs(l)]==int(l>0)

    def force(l):
        assert abs(l) not in axes
        x[abs(l)]=int(l>0)

    for (i,j,a,d),(start,gadgets) in blocks.items():
        for k,z in enumerate(source_key,1):
            if start+k not in axes:
                x[start+k]=z
        for g,p,u,q,v,r,h in gadgets:
            if u in axes or v in axes:
                if not holds(g):
                    force(p)
                if not holds(h):
                    force(r)
                if u in axes and v in axes:
                    force(q)
        for g,p,u,q,v,r,h in gadgets:
            if u in axes or v in axes:
                if u not in axes:
                    x[u]=0
                if v not in axes:
                    x[v]=1
            elif holds(g) or holds(p):
                x[u]=x[v]=0
            elif holds(h) or holds(r):
                x[u]=x[v]=1
            else:
                assert holds(q)
                x[u],x[v]=1,0
    assert {i for i in range(1,total+1) if x[i] is None}==axes
    return x


def verifier(n,f,b,w):
    assert satisfies(f,[0]+w)
    v,g,o,blocks=build(n,f,b)
    cert=sha256()
    pairs=0
    for i,j in combinations(range(1,v+1),2):
        x=face(b,v,o,blocks,w,(i,j))
        # Every clause has a true fixed literal, even before setting the axes.
        assert all(any(x[abs(l)]==int(l>0) for l in c) for c in g)
        for a,d in CORNERS:
            x[i],x[j]=a,d
            assert satisfies(g,x)
        cert.update(bytes(x[1:]))
        pairs+=1
    return dict(n=v,m=len(g),pairs=pairs,keys_checked=4*pairs,
                degree2_dimension=1+v+pairs,face_hash=cert.hexdigest())


def source_cases():
    # All nonempty strict formulas on exactly three variables, no duplicates.
    U=list(product((1,-1),(2,-2),(3,-3)))
    for m in range(1,256):
        f=[c for i,c in enumerate(U) if m>>i&1]
        if m==255:
            yield 'all-eight',3,f,1,None
        else:
            bits=next(list(w) for w in product((0,1),repeat=3) if satisfies(f,[0]+list(w)))
            yield f'subset-{m:03}',3,f,1,bits
    yield 'nae-square',3,[(1,2,3),(-1,-2,-3)],2,[0,1,0]
    yield 'overlap',5,[(1,2,-3),(3,-2,4),(-1,-4,5),(1,-2,-5)],2,[1,0,0,1,1]


def checks(out, repo=None):
    # The optional pinned Unified run is a separate check on instances <= 128.
    native=None
    if repo:
        sys.path.insert(0,str(repo/"benchmarks/unified"))
        from locklab import Solver
        native=Solver()
    rows=[]
    result=[]
    for tag,n,f,b,w in source_cases():
        v,g,o,blocks=build(n,f,b)
        expected='UNSAT' if w is None else 'SAT'
        a=solve(v,g,cap=0)
        assert a['eq']==0 and a['rank']>=4*b*b
        if w is not None:
            item=verifier(n,f,b,w)
            rows.append(dict(case=tag,b=b,**item))
        if native and v<=128:
            r=native.solve(v,g)
            assert r['status']==expected
            result.append(dict(case=tag,n=v,m=len(g),status=r['status'],key=r['key'] or '',
                               main_splits=r['work']['splits'],probes=r['work']['probes']))
    table(out/'faces.csv',rows)
    print('face checks',len(rows),sum(r['pairs'] for r in rows),sum(r['keys_checked'] for r in rows),flush=True)
    if result:
        table(out/'unified.csv',result)
        print('Unified comparison',len(result),sum(r['status']=='UNSAT' for r in result))
    # Exhaustively test the local existential equivalence for every input.
    for g,p,q,r,h in product(range(2),repeat=5):
        assert any((g or p or u) and (not u or q or v) and (not v or r or h)
                   for u,v in CORNERS)==bool(g or h or p or q or r)
    print("all 32 local truth rows matched")


if __name__=='__main__':
    if not __debug__:
        sys.exit("Enable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=ROOT/'rerun')
    p.add_argument("--repo",type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    checks(a.out,a.repo.resolve() if a.repo else None)
