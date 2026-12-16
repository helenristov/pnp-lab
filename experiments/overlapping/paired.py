"""Finite, untrimmed controls for the cycle construction. These test
decoding and exact solutions only. No finite resolution hardness is inferred."""
from verify import *
from itertools import product
def generate(s,seed,state="plain"):
    assert state in ("plain","active","impossible")
    assert s%4==0 and s>=24
    r=Random(seed);Y=list(range(1,s+1));Z=list(range(s+1,2*s+1))
    f=[]
    for i in Y:
        rest=[y for y in Y if y!=i]
        for sg in (1,-1):
            for _ in range(8):
                j,k=r.sample(rest,2)
                f.append((sg*i,-sg*j,-k))
    for _ in range(20*s):
        a,b,c=r.sample(Y,3);u,v=r.choice((-1,1)),r.choice((-1,1));f.append((u*a,v*b,u*v*c))
    r.shuffle(Z)
    left,right,pin=Z[:s//4],Z[s//4:s//2],Z[s//2:]
    extra=(s//24).bit_length()-1
    small=[pin[6*i:6*i+6] for i in range(extra)]
    pin=pin[6*extra:]
    mapped=iter(r.sample(Y,s))
    for g in [left,right]+small:
        for a,b in zip(g,g[1:]+g[:1]):f.append((-a,b,-next(mapped)))
    for a,b in zip(left,r.sample(right,len(right))):
        y=r.choice(Y)
        f.append((a,b,y) if state=='plain' else (-a,b,-y))
    h={i:r.randrange(2) for i in pin}
    # Pin the two long cycles against their implication in the stress test.
    forced={left[0]:1,right[0]:0} if state=='impossible' else {}
    F=[f[:],f[:]]
    for z in Z:
        for t in (0,1):
            for _ in range(5):
                j,k=r.sample(Y,2)
                for v in (0,1):
                    target=forced.get(z,h[z]^v if z in h else None)
                    sign=-1 if t==target else 1
                    F[v].append(((2*t-1)*z,sign*j,sign*k))
    rel=[0]+[i*r.choice([-1,1]) for i in r.sample(Y+Z,2*s)]
    order=r.sample(range(len(F[0])),len(F[0]));ords=[r.sample(range(3),3) for _ in order]
    def hide(g):
        return [tuple(rel[abs(g[k][j])]*(1 if g[k][j]>0 else -1) for j in p) for k,p in zip(order,ords)]
    return list(map(hide,F))
def sat_closure(f,partial):
    a=dict(partial)
    while True:
        old=len(a)
        for c in f:
            if any(a.get(abs(l))==(l>0) for l in c):continue
            lvs=[l for l in c if abs(l) not in a]
            if not lvs:return None
            if len(lvs)==1:a[abs(lvs[0])]=lvs[0]>0
        if len(a)==old:return a
def decode(n,f):
    # Produces verified keys only, never a general proof of completeness.
    occ=Counter(abs(l) for c in f for l in c);Y={i for i in occ if occ[i]>=15}
    pos={i:k+1 for k,i in enumerate(sorted(Y))}
    g=[tuple(pos[abs(l)]*(1 if l>0 else -1) for l in c) for c in f if all(abs(l) in Y for l in c)]
    r,res=core(len(Y),g,set())
    if r!=len(Y) or res is None:return [],[]
    x=res[0]
    frontier=[{i:bool(bit(k)&x) for i,k in pos.items()}]
    layers=[]
    for level in range(qbits(n,f)+1):
        frontier=[z for a in frontier if (z:=sat_closure(f,a)) is not None]
        layers.append([n-len(z) for z in frontier])
        if not frontier or all(len(z)==n for z in frontier) or level==qbits(n,f):break
        new=[]
        for a in frontier:
            if len(a)==n:new.append(a);continue
            i=next(i for i in range(1,n+1) if i not in a)
            for t in [False,True]:new.append({**a,i:t})
        frontier=new
    points=[sum(bit(k) for k,b in a.items() if b) for a in frontier if len(a)==n]
    assert all(valid(f,y) for y in points)
    return sorted(points),layers
def paired(out,jobs=4,ss=(24,32,48,64,96,128),reps=4):
    with TemporaryDirectory() as td:
        exe=build(td,'branches');cx=build(td,'check')
        def task(pair):
            s,seed=pair;n=2*s
            a,b=generate(s,seed)
            assert list(rows(a))==list(rows(b))
            rec=[];trees=[];sets=set()
            for which,f in enumerate([a,b]):
                keys,layers=decode(n,f)
                extra=(s//24).bit_length()-1
                q=2+extra
                assert len(layers)==q+1 and layers[0]==[s//2+6*extra] and layers[-1]==[0]*(1<<q)
                assert len(keys)==1<<q and sets.isdisjoint(keys)
                sets.update(keys)
                rankA=rank(u for u,v in rows(f));assert rankA==n
                masks=[exceptions(f,k) for k in keys]
                assert len(set(masks))==1<<q and rank(x^masks[0] for x in masks)==q
                # Classify each varying row by its truth vector on the models,
                # identifying vectors that differ only by complementation.
                counts=Counter()
                for j in range(len(f)):
                    signature=sum((((masks[0]^x)>>j)&1)<<i for i,x in enumerate(masks))
                    if signature:counts[signature]+=1
                sizes=sorted(counts.values())
                assert sizes==sorted([s//4,10*s//4,10*s//4]+[60]*extra)
                raw=f'{n} {len(f)} 0 4 100000 1\n'+' '.join(str(l) for c in f for l in c)+'\n'
                ok,v,_,_,_,_,_,*pr=sp.check_output([str(exe)],input=raw.encode()).strip().split(b' ',7)
                assert ok==b'1',(s,seed,which)
                line,=data(cx,[(dict(q=0,nodes=int(v)),n,f,pr[0])])
                assert sorted(vector(w) for w in line.split())==keys
                trees.append(f'{seed} {which} '.encode()+pr[0])
                rec.append(dict(seed=seed,n=n,variant=which,sha256=digest(n,f),rows=len(f),rank=rankA,models=len(keys),exception_dimension=q,dependent=' '.join(map(str,sizes)),weight_min=min(m.bit_count() for m in masks),weight_max=max(m.bit_count() for m in masks),verification_nodes=int(v),keys=' '.join(pattern(y,n) for y in keys)))
            return rec,trees
        with ThreadPoolExecutor(jobs) as pool:res=list(pool.map(task,[(s,19200000+100*s+i) for s in ss for i in range(reps)]))
        stats=[r for a,b in res for r in a]
        save(out/'paired.csv',stats);zipped(out/'paired.txt.gz',[v for a,b in res for v in b])
        print(len(stats),'cases. Max verification nodes',max(v['verification_nodes'] for v in stats))
if __name__=='__main__':paired(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
