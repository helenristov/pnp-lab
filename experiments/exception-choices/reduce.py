"""Soundly shrink every surviving cube before testing any of its completions."""
from instances import *
from algebra import *
from analysis import enumerate_cube,affine
import sys
def propagate(c,f):
    # Simultaneous rounds. A clash removes the piece. No further split.
    fixed={j if v=='1' else -j for j,v in enumerate(c,1) if v!='*'}
    remaining=f
    while True:
        clauses=[];units=set()
        for row in remaining:
            if any(v in fixed for v in row):continue
            g=tuple(v for v in row if -v not in fixed)
            if not g:return None
            if len(g)==1:units.add(g[0])
            clauses.append(g)
        if not units:return ''.join('1' if i in fixed else '0' if -i in fixed else '*' for i in range(1,len(c)+1))
        if any(-v in units for v in units):return None
        fixed.update(units);remaining=clauses

def assess(f,cc):
    leaves=[]
    for c in cc:
        s=propagate(c,f)
        if s is not None:leaves.append(s)
    free={1<<i for c in leaves for i,v in enumerate(c) if v=='*'}
    base=[vector(c.replace('*','0')) for c in leaves]
    directions=affine(base,free)
    volume=sum(1<<c.count('*') for c in leaves)
    return leaves,dict(pieces=len(leaves),capacity=volume,free_max=max((c.count('*') for c in leaves),default=''),
                   selector=(volume-1).bit_length() if volume else '',affine_cover=len(directions) if volume else '')
def complete(f,leaves):
    total=0;key=''
    for c in leaves:
        k,v=enumerate_cube(c,f,c.count('*'))
        if k:
            assert v is not None and valid(f,v)
            if not key:key=pattern(v,len(c))
        total+=k
    return total,key
def run(out):
    # The cuts and their propagation are built before any reference data are read.
    results=[];patterns=[]
    for (seed,n,f),raw in zip(instances(),unpack(out/'cuts.txt.gz'),strict=True):
        u,q,stage,vis,L,*cc=raw.decode().split()
        assert int(u)==seed
        record=dict(seed=seed,n=n,q=int(q),stage=stage,nodes=int(vis))
        if stage=='COVER':
            assert int(L)==len(cc) and all(len(c)==n and c.count('*')==int(q) for c in cc)
            leaves,stats=assess(f,cc)
            patterns.append((str(seed)+' '+' '.join(leaves)).encode())
            total,key=complete(f,leaves)
            record.update(**stats,keys=total,answer='SAT' if total else 'UNSAT',key=key)
        else:
            record.update(pieces='',capacity='',free_max='',selector='',affine_cover='',keys='',answer='OPEN',key='')
        results.append(record)
    for r,z in zip(results,reading(out/'census.csv'),strict=True):
        assert r['stage']=='OPEN' or (r['keys']==int(z['keys']) and r['answer']==z['status'])
        if r['answer']=='SAT':assert r['affine_cover']>=int(z['affine_dim']) and r['capacity']>=r['keys']
    save(out/'refined.csv',results);zipped(out/'pieces.txt.gz',patterns)
    print(Counter(r['answer'] for r in results))
    sat=[r for r in results if r['answer']=='SAT']
    print('Affine within q',sum(r['affine_cover']<=r['q'] for r in sat),'Index within q',sum(r['selector']<=r['q'] for r in sat))
    print('Max bits',max(r['selector'] for r in sat),'Max # candidate settings',max(r['capacity'] for r in sat))
    print(next(r for r in results if r['seed']==17012809))
if __name__=='__main__':run(Path(sys.argv[1]))
