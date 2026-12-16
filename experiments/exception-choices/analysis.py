"""Cross-check cuts against the exact censuses. Cubes use x1 on the left.
All 328 matrices have full column rank (checked here). Therefore the key
count and the exception count agree, as do both affine hull dimensions.
"""
from instances import *
from algebra import *
from functools import lru_cache
from collections import Counter
from statistics import median
import sys

@lru_cache(None)
def columns(q):
    z=1<<q
    full=(1<<z)-1
    # Bit i of each integer is the truth value at local assignment i.
    r=[full//((1<<(1<<j))+1) for j in range(q)]
    return full,r,[v^full for v in r]

def enumerate_cube(c,f,q):
    pos={i+1:j for j,i in enumerate(t for t,x in enumerate(c) if x=='*')}
    assert len(pos)==q
    full,neg,yes=columns(q);ok=full
    for row in f:
        values=0
        for l in row:
            j=abs(l)
            if j in pos:values|=(yes if l>0 else neg)[pos[j]]
            elif (c[j-1]=='1')==(l>0):break
        else:
            ok&=values
            if not ok:return 0,None
    if not ok:return 0,None
    w=(ok&-ok).bit_length()-1
    k=vector(c.replace('*','0'))|sum(bit(i) for i,j in pos.items() if w>>j&1)
    return ok.bit_count(),k

def affine(c,directions):
    if not c:return []
    return basis([c[0]^v for v in c[1:]]+list(directions))

def run(out):
    obs=[]
    for (seed,n,f),r,raw,old in zip(instances(),map(json.loads,unpack(out/'hulls.jsonl.gz')),unpack(out/'cuts.txt.gz'),reading(DATA/'note17-budget.csv'),strict=True):
        N=8*len(dimacs(n,f));cols=[0]*n
        for i,c in enumerate(f):
            for j in c:cols[abs(j)-1]|=1<<i
        assert rank(cols)==n
        def image(v):
            e=0
            while v:
                e^=cols[(v&-v).bit_length()-1];v&=v-1
            return e
        mask=solve(n,f,N.bit_length()-1)
        d=r['dim'];count=r['keys'];case,q,stage,visits,L,*cc=raw.decode().split()
        q,visits,L=map(int,(q,visits,L))
        assert seed==int(case)==r['seed']==int(old['seed']) and q==N.bit_length()-1 and visits<=n*n
        varying=0;forced=0;example='';exactbits='';fixed='';vary='';must='';w=''
        if count:
            e=exceptions(f,vector(r['key']))
            assert e==image(vector(r['key']))^sum(t<<i for i,(_,t) in enumerate(rows(f)))
            directions=[image(vector(v)) for v in r['basis']]
            assert rank(directions)==d
            for v in directions:varying|=v
            forced=e&~varying
            exactbits=(count-1).bit_length();fixed=len(f)-varying.bit_count();vary=varying.bit_count()
            must=forced.bit_count();w=e.bit_count()
            if seed==17012809:
                idx=[];p={}
                for j in range(len(f)):
                    a=sum(((v>>j)&1)<<i for i,v in enumerate(directions))
                    while a:
                        b=a.bit_length()-1
                        if b not in p:p[b]=a;idx.append(j);break
                        a^=p[b]
                assert len(idx)==d
                # Construct every vector in the affine hull and test its clauses.
                table=[];keys=[]
                for h in range(1<<d):
                    x=vector(r['key'])
                    for i,g in enumerate(r['basis']):
                        if h>>i&1:x^=vector(g)
                    z=exceptions(f,x)
                    if valid(f,x):keys.append(pattern(x,n))
                    table.append(dict(selector=''.join(str(z>>i&1) for i in idx),key=pattern(x,n),SAT=int(valid(f,x)),weight=z.bit_count(),exceptions=pattern(z,len(f))))
                assert len(set(a['selector'] for a in table))==128 and len(keys)==count
                save(out/'lock128.csv',sorted(table,key=lambda x:x['selector']))
                lines=[dict(row=i+1,clause=' '.join(map(str,c)),independent=int(i in idx),exception='varies' if varying>>i&1 else str(e>>i&1)) for i,c in enumerate(f)]
                save(out/'lock128-rows.csv',lines)
                (out/'lock128.cnf').write_bytes(dimacs(n,f))
        measured='';capbits='';key='';vol='';bound=''
        if stage=='COVER':
            assert L==len(cc)
            base=[];dirs=set()
            measured=0
            for c in cc:
                assert len(c)==n and c.count('*')==q
                ct,ky=enumerate_cube(c,f,q)
                measured+=ct
                if ky is not None and not key:
                    assert valid(f,ky);key=pattern(ky,n)
                base.append(vector(c.replace('*','0')))
                dirs.update(1<<j for j,x in enumerate(c) if x=='*')
            assert measured==count
            vol=L<<q
            capbits=(vol-1).bit_length() if vol else ''
            bound=len(affine(base,dirs)) if L else ''
            if count:assert d<=bound and exactbits<=capbits
        else:assert stage=='OPEN' and visits==n*n and not cc
        obs.append(dict(seed=seed,n=n,N=N,m=len(f),sha256=old['sha256'],previous=old['direct'],previous_probes=old['probe'],status=r['status'],keys=count,index_bits=exactbits,affine_dim=d,rank=n,constant_rows=fixed,varying_rows=vary,fixed_exceptions=must,sample_weight=w,tree_nodes=r['nodes'],log_budget=q,mask_size=mask['mask'],mask_verdict=mask['verdict'],cut=stage,visits=visits,cubes=L if stage=='COVER' else '',capacity=vol,choice_bits=capbits,hull_bound=bound,found=measured,key=key))
    save(out/'census.csv',obs)
    summary=[]
    for n in list(dict.fromkeys(a['n'] for a in obs))+['All']:
        v=[a for a in obs if a['n']==n or n=='All']
        s=[a for a in v if a['keys']]
        ok=[a for a in v if a['cut']=='COVER']
        stats=dict(n=n,cases=len(v),sat=len(s),unsat=len(v)-len(s),census_median_dimension=median(a['affine_dim'] for a in s),max_dimension=max(a['affine_dim'] for a in s),hull_within_log=sum(a['affine_dim']<=a['log_budget'] for a in s),index_within_log=sum(a['index_bits']<=a['log_budget'] for a in s),completed=len(ok),cut_sat=sum(bool(a['keys']) for a in ok),cut_unsat=sum(not a['keys'] for a in ok),max_choice_bits=max((a['choice_bits'] or 0 for a in ok),default=''),mask_keys=sum(a['mask_verdict']=='SAT' for a in v))
        summary.append(stats);print(*stats.values())
    save(out/'counts.csv',summary)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    run(Path(sys.argv[1]))
