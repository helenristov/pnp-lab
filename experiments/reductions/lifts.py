"""Replay Note 20 group discovery on new and original synthetic signed CNFs."""
from storage import ROOT,pack,unpack,writecsv
from families import plane,three,regular,weave,cylinder,serialize
import sys,tempfile,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(ROOT/'prior'))
from construct import base,hide,digest
from discover import solve as find_groups,Signed
from audit import verify
from build import build
import numpy as np
from method import decide,keystring

def lift(n,src):
    regular(n,src)
    f=np.empty((n*2160,3),dtype=np.int32)
    v=base()['equal']
    f[:n*1080].reshape(n,1080,3)[:]=v[None,:,:]+81*np.arange(n,dtype=np.int32)[:,None,None]*np.sign(v)[None,:,:]
    k=np.arange(81,dtype=np.int32)
    rule=np.array([np.stack([k,(k+j)%81,(k+2*j)%81],axis=1) for j in range(10)],np.int32)+1
    a=f[n*1080:].reshape(len(src),10,81,3)
    a[:]=81*np.array(src,np.int32)[:,None,None,:]+rule[None,:,:,:]
    a[:,5:]*=-1
    return f

def normalize(f,m):
    """Tautologies vanish. Remaining triples must pair with their negations.
    Recover a simultaneous variable polarity by parity propagation."""
    rows=set();g=int(np.max(np.abs(m)))
    for i in range(0,len(f),100000):
        a=f[i:i+100000]
        v=m[np.abs(a)]*np.sign(a)
        x,y,z=v.T
        t=v[(x!=-y)&(x!=-z)&(y!=-z)]
        if len(t):rows.update(map(tuple,np.unique(np.sort(t,axis=1),axis=0).tolist()))
    uf=Signed(g)
    for row in sorted(rows):
        assert len(set(map(abs,row)))==3 and tuple(sorted(-v for v in row)) in rows
        uf.union(row[0],row[1]);uf.union(row[0],row[2])
    assert not uf.conflict
    sign=np.sign(uf.mapping())
    clauses=set()
    for t in rows:
        assert len({np.sign(l)*sign[abs(l)] for l in t})==1
        clauses.add(tuple(sorted(abs(l)-1 for l in t)))
    assert len(rows)==2*len(clauses)
    return sorted(clauses),sign

def cases():
    for t,k,F in [('plane',9,plane()),('three',12,three(4)),('three',27,three(9)),('cycle',27,cylinder(9,'turn'))]:
        yield 'old-'+t+'-'+str(k),77700+k,k,F
    for kind,k in [('straight',7),('swap',7),('turn',7),('turn',81)]:
        yield f'{kind}-{k}',2100300+k,3*k,cylinder(k,kind)
    for h in [1,4,16,32]:
        yield f'weave-{h}',2101000+h,96*h,weave(h,2102000+h)

def run(dest,exe):
    old={('old-'+r['form']+'-'+r['source']):r for r in csv.DictReader((ROOT/'prior/residual.csv').open())}
    out=[]
    folder=dest/'bridge';folder.mkdir(parents=True,exist_ok=True)
    for name,seed,n,src in cases():
        d=81*n
        f,code=hide(d,lift(n,src),seed)
        del code
        raw=digest(f)
        if name in old:assert old[name]['sha256']==raw
        info,ev,m=find_groups(d,f,exe/'local')
        proof=dict(events=ev,mapping=m.tolist())
        logs=folder/(name+'.proof.json.gz')
        pack(logs,proof)
        previous,total,sizes=verify(d,f,unpack(logs),exe/'check',True)
        assert sizes==[81]*n and previous==info['result'] and total==info['keys']
        F,sign=normalize(f,m)
        regular(n,F)
        b=serialize(n,F)
        (folder/(name+'.nae')).write_bytes(b)
        status,x,report=decide(n,F)
        assert status!='OPEN'
        if name in old:
            cnt=int(old[name]['independent_count'])
            if report['count'] is not None:assert report['count']==cnt
            assert status==('SAT' if cnt else 'UNSAT')
        if previous!='OPEN':assert previous==status
        large=None
        if x:
            values=np.array([0]+[2*v-1 for v in x],np.int32)
            bits=values[np.abs(m)]*sign[np.abs(m)]*np.sign(m)
            assert np.all((bits[np.abs(f)]==np.sign(f)).any(axis=1))
            large=keystring([int(t>0) for t in bits[1:]])
        pack(folder/(name+'.result.json.gz'),dict(status=status,group_key=keystring(x),expanded_key=large,orientation=sign.tolist(),**report))
        out.append(dict(id=name,seed=seed,dials=d,clauses=len(f),groups=n,nae_rows=len(F),prior_decision=previous,
             prior_color=old[name]['color_result'] if name in old else '',route=report['route'],outcome=status,
             count=report['count'],lifted_key_checked='yes' if x else '',local_nodes=info['nodes'],
             sha256=raw,quotient_sha256=hashlib.sha256(b).hexdigest()))
        print(name,d,n,previous,'->',status,report['route'],report['count'],flush=True)
        del f,ev,proof
    writecsv(dest/'lifts.csv',out)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use assertions')
    with tempfile.TemporaryDirectory() as t:run(Path(sys.argv[1]),build(t))

