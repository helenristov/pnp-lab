"""Designed finite analogues. The supports here are raw, not girth-trimmed.
The mask's locations are learnable by design on the positive arm.
"""
from instances import *
from algebra import *
from random import Random
from collections import Counter
def plant(n,seed):
    rng=Random(seed)
    f=[]
    for i in range(1,n+1):
        other=list(range(1,i))+list(range(i+1,n+1))
        for e in range(16):
            j,k=rng.sample(other,2)
            f.append((i,-j,-k) if e<8 else (-i,j,-k))
    for _ in range(40*n):
        a=rng.sample(range(1,n+1),3);t=rng.randrange(4)
        f.append(tuple(v if t==3 or t==j else -v for j,v in enumerate(a)))
    marked=matching(n,f)
    t=len(marked)//2
    assert t>0
    target=set(rng.sample(sorted(marked),t))
    free=set();hidden=set()
    for i in rng.sample(range(len(f)),len(f)):
        a=variables(f[i])
        if free.isdisjoint(a):
            hidden.add(i);free.update(a)
            if len(hidden)==t:break
    assert len(hidden)==t
    def alter(which):
        g=f.copy()
        for j in sorted(which):
            c=list(g[j])
            j0=rng.choice([k for k,x in enumerate(c) if x<0] or [0,1,2])
            c[j0]=-c[j0];g[j]=tuple(c)
        return g
    alt1=alter(target);alt2=alter(hidden)
    seven=[tuple(v if b&(1<<k) else -v for k,v in enumerate(variables(c))) for c,b in zip(f,[rng.randrange(1,8) for _ in f])]
    # Same signed permutation and same shuffles in every arm.
    pi=rng.sample(range(1,n+1),n);mask=[rng.choice([-1,1]) for i in pi]
    key=sum(bit(j) for i,j in enumerate(pi) if mask[i]>0)
    order=rng.sample(range(len(f)),len(f));perm=[rng.sample(range(3),3) for _ in order]
    for family,z in [('odd',f),('marked',alt1),('unmarked',alt2),('seven',seven)]:
        def convert(x):return pi[abs(x)-1]*mask[abs(x)-1]*(1 if x>0 else -1)
        g=[tuple(convert(z[j][k]) for k in ps) for j,ps in zip(order,perm)]
        assert valid(g,key)
        assert {order[i] for i in matching(n,g)}==marked
        yield family,g,key
def archive_inputs(repo):
    d=repo/'benchmarks'/'data'
    src=d/'inputs.jsonl.gz'
    assert sha256(src.read_bytes()).hexdigest()=='759621ed9067ec3bf0ea660696a374d7af9465a4977d2d4e88e3dca02f2be860'
    with gzip.open(src,'rt') as s:
        for name,group,n,f in map(json.loads,s):yield name,group,n,f
def run(out,repo=None):
    obs=[]
    for n in (32,64,128,256,512):
        for i in range(6):
            seed=18000000+100*n+i
            for group,g,key in plant(n,seed):
                res=solve(n,g,0)
                err=exceptions(g,key);M=matching(n,g)
                outside=err.bit_count()-sum((err>>j)&1 for j in M)
                assert group!='marked' or not outside
                if res['verdict']=='SAT':assert valid(g,vector(res['key']))
                obs.append(dict(seed=seed,n=n,m=len(g),group=group,sha256=digest(n,g),
                  planted=pattern(key,n),errors=err.bit_count(),outside=outside,**res))
                if seed==18012800:
                    (out/('trial-'+group+'.cnf')).write_bytes(dimacs(n,g))
        print(n,[(k,sum(r['verdict']=='SAT' for r in obs if r['n']==n and r['group']==k)) for k in ['odd','marked','unmarked','seven']],flush=True)
    save(out/'controls.csv',obs)
    print("Number of detected-position exceptions",sum(r['errors'] for r in obs if r['group']=='marked'))
    if repo:
        t=[]
        for name,group,n,f in archive_inputs(repo):
            res=solve(n,f,(8*len(dimacs(n,f))).bit_length()-1)
            t.append(dict(case=name,group=group,n=n,sha256=digest(n,f),**res))
        labels={a['case']:a['expected'] for a in reading(repo/'benchmarks/data/labels.csv')}
        assert len(t)==2160 and all(labels[a['case']]=='SAT' for a in t if a['verdict']=='SAT')
        save(out/'archive.csv',t)
        print(Counter((r['group'],r['verdict']) for r in t))
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
