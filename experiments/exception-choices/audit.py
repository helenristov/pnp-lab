"""Independent small-instance checks, algebra, and negative controls."""
from instances import *
from algebra import *
from stress import solve_two
from reduce import assess,complete
import os,sys,subprocess as sp
from tempfile import TemporaryDirectory

def truth(f,x):
    t=[sum((x>>(abs(v)-1)&1)==int(v>0) for v in c) for c in f]
    return all(t),sum((1-int(a%2))<<i for i,a in enumerate(t))
def check_small(out):
    with TemporaryDirectory() as td:
        gen,checker,front=[Path(td)/p for p in ('cover','verify','frontier')]
        for e in (gen,checker,front):sp.run([os.getenv("CXX","c++"),"-std=c++17","-O2",str(HOME/(e.name+'.cpp')),"-o",str(e)],check=True)
        rng=Random(22025)
        def problems():
            for mask in range(256):
                yield 3,[tuple((1 if j>>i&1 else -1)*(i+1) for i in range(3)) for j in range(8) if mask>>j&1]
            for _ in range(256):
                n=rng.randint(4,9)
                yield n,[tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3)) for i in range(rng.randint(1,6*n))]
        count=0;skips=0
        for n,f in problems():
            count+=1
            vals=[truth(f,x) for x in range(1<<n)]
            keys=[x for x,v in enumerate(vals) if v[0]]
            patterns={vals[x][1] for x in keys}
            assert all((valid(f,x),exceptions(f,x))==v for x,v in enumerate(vals))
            d=rank(x^keys[0] for x in keys)
            assert rank(e^next(iter(patterns)) for e in patterns)<=d
            M=matching(n,f)
            assert len({abs(l) for j in M for l in f[j]})==3*len(M)
            a=solve(n,f,n)
            a2=solve_two(n,f)
            best=min(sum((err>>j)&1 for j in range(len(f)) if j not in M) for _,err in vals)
            assert a2['syndrome']==(best if best<=2 else 'over2')
            if a2['answer']=='SAT':assert vector(a2['key']) in keys
            works=[x for x in keys if all((vals[x][1]>>j&1)==0 or j in M for j in range(len(f)))]
            assert (a['verdict']=='SAT')==bool(works)
            raw=dimacs(n,f)
            if f:
                tr=sp.check_output([str(gen)],input=raw)
                if tr.strip()!=b'OPEN':
                    z=sp.check_output([str(checker)],input=raw+tr).decode().splitlines()
                    assert list(map(int,z[0].split()[-2:]))==[len(keys),d]
                    if keys:
                        w=vector(z[1]);assert w in keys
                        b=[vector(s) for s in z[2:]]
                        assert rank(b)==rank(b+[x^w for x in keys])==d
                        assert rank(exceptions(f,x^w)^exceptions(f,w) for x in b)==rank(e^next(iter(patterns)) for e in patterns)
                else:skips+=1
            state,v,m,*cc=sp.check_output([str(front)],input=b'2\n'+raw).decode().split()
            if state=='COVER':
                data,_=assess(f,cc)
                assert complete(f,data)[0]==len(keys)
            else:assert state=='OPEN'
        # Negative test on a known SAT case. A single false conflict must fail.
        raw=dimacs(3,[(1,2,3)])
        assert sp.run([str(checker)],input=raw+b'0\n',capture_output=True).returncode!=0
        print('Exhaustive truth checks',count,'generator budget skips',skips,'one deliberate failure rejected')
    # Every possible assignment for the cyclic pair construction.
    for n in (4,5,7,8,10,11):
        f=[(s*(i+1),(i+1)%n+1,(i+2)%n+1) for i in range(n) for s in (1,-1)]
        seq=[truth(f,x) for x in range(1<<n)]
        assert all(e.bit_count()==n for b,e in seq)
        good=[e for b,e in seq if b]
        assert rank(e^good[0] for e in good)==n and len(good)>=1<<(n//2)
    # All eight inputs to the one-pattern construction.
    g=[(1,2,3),(-1,2,3),(1,-2,3),(1,2,-3),(-1,-2,-3)]
    for x in range(8):
        ok,e=truth(g,x)
        assert ok==(x.bit_count()==2)
        if ok:assert e==1
    # Check the archived, larger truth tables.
    z=list(reading(out/'lock128.csv'));sat=[r for r in z if r['SAT']=='1']
    f=next(f for seed,n,f in instances() if seed==17012809)
    assert len(sat)==50 and len(z)==128 and len({r['selector'] for r in z})==128
    assert (min(int(r['weight']) for r in sat),max(int(r['weight']) for r in sat))==(210,222)
    for r in z:
        b,e=truth(f,vector(r['key']))
        assert int(b)==int(r['SAT']) and e==vector(r['exceptions'])
    old=[r for r in reading(out/'census.csv') if r['previous']==r['previous_probes']=='OPEN']
    assert len(old)==9 and all(r['status']=='UNSAT' for r in old)
    assert sum(int(r['tree_nodes']) for r in old)==2640221
    print('Six cyclic tests, fixed-pattern gadget, 128-dial map and nine proof totals checked.')
if __name__=='__main__':
    import resource
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    if not __debug__:raise SystemExit('Enable assertions')
    check_small(Path(sys.argv[1]) if len(sys.argv)>1 else DATA)
