"""Enumerate the 128-dial leaf, translate every clause, and check the
parity-only indistinguishability family and the planted-model constants."""
from verify import *
from itertools import product
from math import log2
def dump(p,s):p.write_text(json.dumps(s,indent=2,sort_keys=True)+'\n')
def example(out):
    seed,n,f=next(row for row in instances() if row[0]==17012809)
    bits=next(a.decode().split()[2:] for a in unpack(out/'existing-pieces.txt.gz') if a.startswith(b'17012809 signed3 '))
    (c,)=bits
    free=[i+1 for i,x in enumerate(c) if x=='*'];x0=vector(c.replace('*','0'))
    lines=[];res=[]
    for j,(cl,(a,b)) in enumerate(zip(f,rows(f)),1):
        vs=sorted(abs(v) for v in cl if abs(v) in free)
        off=((a&x0).bit_count()&1)^b
        r='true' if any((x>0)==bool(x0&bit(x)) for x in cl if abs(x) not in free) else ' '.join(str(x) for x in cl if abs(x) in free)
        if r!='true':res.append([j,r])
        lines.append(dict(row=j,clause=' '.join(map(str,cl)),b=b,constant=off,dependencies=len(vs),xor_dials=' '.join(map(str,vs)),residual=r))
    old={r['key']:r for r in reading(HOME/'reference/lock128.csv')}
    keys=[];trial=[];yes=[]
    for u in product((0,1),repeat=len(free)):
        x=x0|sum(bit(k)*v for k,v in zip(free,u))
        mask=exceptions(f,x);key=pattern(x,n)
        truth=[sum(bool(bit(l)&x)==(l>0) for l in cl) for cl in f]
        ok=min(truth)>0
        assert ok==valid(f,x) and int(old[key]['SAT'])==int(ok)
        assert pattern(mask,len(f))==old[key]['exceptions']==''.join('1' if v in (0,2) else '0' for v in truth)
        assert all(((mask>>i)&1)==(d['constant']^(sum((x>>(int(j)-1))&1 for j in d['xor_dials'].split())&1)) for i,d in enumerate(lines))
        if ok:keys.append(x);yes.append(mask)
        trial.append(dict(selector=''.join(map(str,u)),key=key,SAT=int(ok),weight=mask.bit_count(),exceptions=pattern(mask,len(f))))
    assert set(old)=={r['key'] for r in trial}
    always=maybe=yes[0]
    for a in yes:always&=a;maybe|=a
    counts=Counter(v['dependencies'] for v in lines)
    assert len(free)==7 and len(yes)==50 and len(set(yes))==50
    summary=dict(cube=c,free=free,residual=res,clauses=len(f),free_counts=counts,rank=rank(a for a,b in rows(f)),models=len(keys),
        fixed=always.bit_count(),variable=(always^maybe).bit_count(),weight=[min(a.bit_count() for a in yes),max(a.bit_count() for a in yes)],affine_dim=rank(y^yes[0] for y in yes),min_index_bits=(len(yes)-1).bit_length())
    print(summary);dump(out/'example.json',summary);save(out/'example-map.csv',lines);save(out/'example-keys.csv',trial)
    (out/'example.cnf').write_bytes(dimacs(n,f))
def cyclic(out):
    trials=[]
    for n in (4,5,7,8,10):
        prior=None;images=set();num=0
        for h in range(1<<n):
            f=[]
            for i in range(n):
                l=(i+1)*(1 if (h>>i)&1 else -1)
                g=[(l,((i+1)%n+1)*s,((i+2)%n+1)*t) for s,t in product((-1,1),repeat=2)]
                f.extend(sorted(g,key=lambda c:next(rows([c]))[1]))
            summ=tuple(rows(f))
            if prior is None:prior=summ
            assert prior==summ
            mask=exceptions(f,h);images.add(mask)
            assert mask.bit_count()==2*n and valid(f,h)
            # Exhaustive scalar assignment testing, independent of parity arithmetic.
            found=[x for x in range(1<<n) if valid(f,x)]
            assert found==[h]
            num+=1<<n
        assert rank(a for a,b in prior)==n and len(images)==1<<n
        trials.append(dict(n=n,locks=1<<n,assignments_tested=num,shared_parity_tables=1,distinct_masks=len(images),rank=n,exceptions_per_key=2*n))
    save(out/'cyclic.csv',trials)
def rates(out):
    def h(x):return -x*log2(x)-(1-x)*log2(1-x)
    def d(x,y):return x*log2(x/y)+(1-x)*log2((1-x)/(1-y))
    alpha=4.26;t=.37;delta=.23;rho=.025;p=3/7*(1-(1-delta)**3)
    r=dict(p=p,atypical=alpha*d(t,3/7),near=1-h(delta)-alpha*(log2(8/7)+t*log2(3/4)),deficit=alpha*d(rho,p)-1,far=alpha*rho*log2(4/3))
    assert min(r.values())>.04
    print(r);dump(out/'rates.json',r)
def small(out):
    rng=Random(191047)
    items=[];modes=list(range(5))
    with TemporaryDirectory() as td:
        a=build(td,'branches');b=build(td,'check')
        for n in [5,8,11,14]:
            for i in range(15):
                f=[tuple(v*rng.choice((1,-1)) for v in rng.sample(range(1,n+1),3)) for _ in range(n*(i%7))]
                q=2
                z=' '.join(str(l) for c in f for l in c)
                blob=''.join(f'{n} {len(f)} {q} {k} {1<<(n+1)} 1\n{z}\n' for k in modes).encode()
                expected={pattern(x,n) for x in range(1<<n) if valid(f,x)}
                for md,t in zip(modes,sp.check_output([str(a)],input=blob).splitlines(),strict=True):
                    ok,v,_,_,_,_,_,proof=t.split(b' ',7)
                    assert ok==b'1'
                    raw,=data(b,[(dict(q=q,nodes=int(v)),n,f,proof)])
                    cubes=raw.split()
                    info=verify_cubes(n,f,cubes,q)
                    assert info['keys']==len(expected)
                    got=set()
                    for c in cubes:
                        for w in product('01',repeat=c.count('*')):
                            it=iter(w);k=''.join(next(it) if x=='*' else x for x in c)
                            if valid(f,vector(k)):assert k not in got;got.add(k)
                    assert got==expected
                    items.append(dict(n=n,case=i,sha256=digest(n,f),mode=MODES[md],q=q,nodes=int(v),keys=len(got),pieces=len(cubes)))
    save(out/'small.csv',items)
if __name__=='__main__':
    out=Path(sys.argv[1]);example(out);rates(out);cyclic(out);small(out)
