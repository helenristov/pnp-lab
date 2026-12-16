"""A reduction from positive, linear, 4-regular not-all-equal 3-SAT."""
from construct import np,base,hide,digest,fingerprint
from discover import solve
from audit import verify,proofs
from run import save
from coloring import rainbow
from pathlib import Path
import sys,json,gzip
from itertools import product,combinations
from collections import Counter

def source(k,cycle=False):
    if cycle:
        assert k==27
        return [(i,(i+1)%27,(i+3)%27) for i in range(27)]+[(i,i+9,i+18) for i in range(9)]
    if k==9: # affine plane of order three
        return [(a,b,c) for a,b,c in combinations(range(9),3)
                if (a+b+c)%3==0 and (a//3+b//3+c//3)%3==0]
    q=k//3
    assert q>=4 and k==3*q
    return [(i,q+(i+j)%q,2*q+(i+2*j)%q) for i in range(q) for j in range(4)] if q!=4 else [
       (i,4+j,8+(i+j)%4) for i in range(4) for j in range(4)]
def lift(k,triples):
    assert Counter(x for r in triples for x in r)==Counter({i:4 for i in range(k)})
    assert all(len(set(r))==3 for r in triples)
    assert max(Counter(tuple(sorted(t)) for r in triples for t in combinations(r,2)).values())==1
    a=np.vstack([base()['equal']+81*i*np.sign(base()['equal']) for i in range(k)])
    b=np.array([(1 if h<5 else -1)*np.array([1+81*u+i,1+81*v+(i+h)%81,1+81*w+(i+2*h)%81])
                for u,v,w in triples for h in range(10) for i in range(81)],np.int32)
    return np.vstack([a,b])
def allkeys(k,src):
    # Reference search uses the generator only after the blind extraction.
    end=[[] for _ in range(k)]
    for i in src:
        a,b,c=sorted(i)
        end[c].append((a,b))
    def walk(p):
        j=len(p)
        if j==k:
            yield p
            return
        for bit in [0,1]:
            if any(p[a]==p[b]==bit for a,b in end[j]):continue
            yield from walk(p+(bit,))
    # Interleave the tripartite variables for a smaller verification tree.
    if k in (12,27) and all(a<k//3<=b<2*k//3<=c for a,b,c in src):
        order=[i for j in range(k//3) for i in (j,j+k//3,j+2*k//3)]
        perm=[order.index(i) for i in range(k)]
        end=[[] for _ in range(k)]
        for i in src:
            a,b,c=sorted(perm[t] for t in i)
            end[c].append((a,b))
        return [tuple(x[j] for j in perm) for x in walk(())]
    return list(walk(()))

def go(path,binpath):
    records=[]
    (path/'proofs').mkdir(exist_ok=True,parents=True)
    for k,cycle in [(9,False),(12,False),(27,False),(27,True)]:
        src=source(k,cycle);n=81*k
        original=lift(k,src)
        f,code=hide(n,original.copy(),77700+k)
        fp,cnt=fingerprint(n,f);assert cnt==40
        pairs=np.array([np.sort(np.abs(f[:,[x,y]]),axis=1) for x,y in combinations(range(3),2)]).reshape(-1,2)
        assert len(np.unique(pairs,axis=0))==3*len(f)
        info,ev,m=solve(n,f,binpath/'local')
        label='cycle' if cycle else ('plane' if k==9 else 'three')
        dst=path/'proofs'/f'residual-{label}-{k}.json.gz'
        data=json.dumps(dict(mapping=m.tolist(),events=ev),separators=(',',':')).encode()
        dst.write_bytes(gzip.compress(data,compresslevel=5,mtime=0))
        result,count,sizes=verify(n,f,proofs(dst),binpath/'check',True)
        assert result==info['result'] and count==info['keys']
        assert sizes==[81]*k
        extra,d,tested,good,key=rainbow(n,f,m)
        if key:
            (path/f'key-{label}-{k}.txt').write_text(key+'\n')
        models=allkeys(k,src)
        known=len(models)
        # Are any two nonconstant source variables forced together?
        pairs=sum(len({x[a]^x[b] for x in models})==1 for a,b in combinations(range(k),2))
        if models:assert pairs==0
        if count is not None:assert known==count
        labels=(m[np.abs(code)]*np.sign(code)).reshape(k,81)
        assert np.all(labels==labels[:,0:1]) and len(set(abs(labels[:,0])))==k
        # Distinct groups are unconstrained in pairs on the tripartite examples.
        if models:
            test=np.repeat(np.array(models[0])*2-1,81)
            b=np.zeros(n+1,dtype=np.int8);b[abs(code)]=np.sign(code)*test
            assert np.all((b[np.abs(f)]==np.sign(f)).any(axis=1))
            (path/f'reference-{label}-{k}.txt').write_text(''.join('1' if t==1 else '0' for t in b[1:])+'\n')
        rec=dict(form=label,source=k,n=n,clauses=len(f),each_sign=cnt,groups=info['groups'],
                 residual_cap=(len(f)*96).bit_length()-1,result=result,keys=count,
                 color_result=extra,dimension=d,tested=tested,rainbows=good,independent_count=known,remaining_links=pairs if models else '',proofs=len(ev),nodes=info['nodes'],sha256=digest(f))
        records.append(rec);print(rec,flush=True)
    save(path/'residual.csv',records)
if __name__=='__main__':go(Path(sys.argv[1]),Path(sys.argv[2]))
