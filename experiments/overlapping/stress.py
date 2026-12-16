"""Same parity equations. Compare passive, binding and inconsistent joins."""
from paired import *
def stress(out,jobs=4):
    controls={(int(a['seed']),int(a['variant'])):a for a in reading(out/'paired.csv')}
    with TemporaryDirectory() as td:
        ex=build(td,'branches');cx=build(td,'check')
        def test(p):
            s,seed,state=p;n=2*s
            baseline=generate(s,seed);rec=[];proofs=[]
            for v,f in enumerate(generate(s,seed,state)):
                prior=controls[seed,v];k=int(prior['exception_dimension'])
                assert prior['sha256']==digest(n,baseline[v])
                assert list(rows(f))==list(rows(baseline[v]))
                keys,layers=decode(n,f)
                # Decode alone does not warrant reporting UNSAT.
                expected=3*(1<<(k-2)) if state=='active' else 0
                assert len(keys)==expected
                assert set(pattern(x,n) for x in keys)<set(prior['keys'].split())
                raw=f'{n} {len(f)} 0 4 100000 1\n'+' '.join(str(y) for c in f for y in c)+'\n'
                ok,nodes,_,_,_,_,_,*pr=sp.check_output([str(ex)],input=raw.encode()).strip().split(b' ',7)
                assert ok==b'1'
                line,=data(cx,[(dict(q=0,nodes=int(nodes)),n,f,pr[0])])
                models=sorted(vector(x) for x in line.split())
                assert models==keys
                masks=[exceptions(f,x) for x in keys];dim='';changed='';vary=''
                if models:
                    dim=rank(x^masks[0] for x in masks)
                    changed=sum(a!=b for a,b in zip(f,baseline[v]))
                    assert changed==s//4 and dim==k
                    M=0
                    for x in masks:M|=x^masks[0]
                    vary=M.bit_count()
                    assert vary==sum(map(int,prior['dependent'].split()))
                    assert all(M>>j&1 for j,c in enumerate(f) if c!=baseline[v][j])
                rec.append(dict(seed=seed,n=n,variant=v,state=state,sha256=digest(n,f),same_Ab=1,original_keys=prior['models'],keys=len(keys),affine_dim=dim,varying_rows=vary,binding_rows=changed,decoder='FOUND' if keys else 'OPEN',checked='SAT' if models else 'UNSAT',proof_nodes=int(nodes),models=' '.join(pattern(x,n) for x in keys)))
                proofs.append(f'{seed} {v} {state} '.encode()+pr[0])
            return rec,proofs
        with ThreadPoolExecutor(jobs) as pool:res=list(pool.map(test,[(s,19200000+s*100+i,state) for s in (24,32,48,64,96,128) for i in range(4) for state in ('active','impossible')]))
    stats=[r for x,y in res for r in x]
    save(out/'stress.csv',stats);zipped(out/'stress.txt.gz',[p for x,y in res for p in y])
    print('Stress results',Counter((r['n'],r['keys']) for r in stats))
if __name__=='__main__':stress(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
