"""Replay all split certificates and enumerate the terminal local truth tables.
The exact answers from Note 18 enter only after making and checking the covers."""
from study import *
from terminal import enumerate_cube,affine
from algebra import *
from collections import Counter
def verify_cubes(n,f,cubes,q):
    total=0;volume=0;point='';indices=[];dirs=set();maxfree=-1
    for c in cubes:
        u=c.count('*')
        assert len(c)==n and u<=q and set(c)<={'0','1','*'}
        volume+=1<<u;maxfree=max(maxfree,u)
        ct,ky=enumerate_cube(c,f,u)
        if ct and not point:
            assert ky is not None and valid(f,ky);point=pattern(ky,n)
        total+=ct
        indices.append(vector(c.replace('*','0')))
        dirs.update(1<<i for i,v in enumerate(c) if v=='*')
    cover=affine(indices,dirs)
    return dict(capacity=volume,bits=(volume-1).bit_length() if volume else '',maxfree=maxfree if volume else '',cover_dim=len(cover) if volume else '',keys=total,answer='SAT' if total else 'UNSAT',key=point)
def data(exe,items):
    lines=['%d'%len(items)]
    for row,n,f,pr in items:
        lines.append(f"{n} {len(f)} {row['q']} {row['nodes']}")
        lines.append(' '.join(str(v) for c in f for v in c))
        lines.append(pr.decode())
    return sp.check_output([str(exe)],input=('\n'.join(lines)+'\n').encode()).decode().splitlines()
def check_set(out,name,jobs):
    existing=(name=='existing')
    ref={int(a['seed']):a for a in reading(HOME/'reference'/'census.csv')}
    ins={i:(n,f) for i,n,f in (instances() if existing else fresh())}
    trees=unpack(out/(name+'-trees.txt.gz'))
    stats=list(reading(out/(name+'-runs.csv')))
    assert len(stats)==len(ins)*(5 if existing else 3)
    labels={};raw=[];records=[];allcubes=[];modes=MODES if existing else [MODES[i] for i in [0,3,4]]
    assert [(int(a['seed']),a['mode']) for a in stats]==[(s,m) for s in ins for m in modes]
    for row,rawline in zip(stats,trees,strict=True):
        idcode,mode,pr=rawline.strip().split(b' ',2)
        s=int(idcode);n,f=ins[s];limit=n*n
        assert row['seed']==idcode.decode() and row['mode']==mode.decode() and digest(n,f)==row['sha256']
        assert int(row['nodes'])<=limit and int(row['q'])==qbits(n,f)
        if pr==b'OPEN':assert int(row['nodes'])==limit and row['complete']=='0'
        else:
            assert row['complete']=='1' and pr.count(b' ')+1==int(row['nodes'])
            raw.append((row,n,f,pr))
    with TemporaryDirectory() as td:
        exe=build(td,'check')
        def checkone(block):return data(exe,block)
        with ThreadPoolExecutor(jobs) as pool:
            checked=[a for z in pool.map(checkone,[raw[i:i+18] for i in range(0,len(raw),18)]) for a in z]
        it=iter(checked)
        for r in stats:
            seed=int(r['seed']);n,f=ins[seed]
            if not int(r['complete']):
                v=dict(capacity='',bits='',maxfree='',cover_dim='',keys='',answer='OPEN',key='')
            else:
                cubes=next(it).split()
                assert int(r['leaves_visited'])==len(cubes)
                v=verify_cubes(n,f,cubes,int(r['q']))
                assert labels.setdefault(seed,v['keys'])==v['keys']
                allcubes.append((' '.join([str(seed),r['mode']]+cubes)).encode())
            if existing:
                old=ref[seed]
                assert r['sha256']==old['sha256']
                if v['answer']!='OPEN':
                    assert v['keys']==int(old['keys'])
                    if v['keys']:assert v['cover_dim']>=int(old['affine_dim'])
                if r['mode']=='count':
                    assert r['nodes']==old['visits']
                    assert bool(int(r['complete']))==(old['cut']=='COVER')
            records.append(dict(**r,**v))
        assert next(it,None) is None
        # Reject a false one-node proof of a conflict. Input is satisfiable.
        fail=sp.run([str(exe)],input=b'1\n3 1 1 1\n1 2 3\n0\n',capture_output=True)
        assert fail.returncode==2
    save(out/(name+'-checked.csv'),records)
    zipped(out/(name+'-pieces.txt.gz'),allcubes)
    print(name,Counter((r['mode'],r['answer']) for r in records))
    print(name,'cases with a completed tree',len(labels))
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    for name in ['existing','fresh']:check_set(Path(sys.argv[1]),name,int(sys.argv[2]) if len(sys.argv)>2 else 4)
