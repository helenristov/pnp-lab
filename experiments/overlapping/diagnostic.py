"""Independent-budget follow-up. Rerun ONLY unresolved instances to zero free
variables with 16*n^2 nodes. The early exit on a verified key is not a cover.
Check every UNSAT tree with check.cpp. All old and fresh inputs are unaltered."""
from verify import *
def direct(td):
    s=(HOME/'branches.cpp').read_text()
    parts=[('if(!walk(p))return false;', 'if(!walk(p))return false;if(kept)return true;'),
           ('if(ok&&output)for(int x:solver.cert)cout<<" "<<x;',
            'if(ok&&solver.kept){cout<<" ";for(int i=1;i<=n;i++)cout<<(solver.value[i]==1?1:0);}else if(ok&&output)for(int x:solver.cert)cout<<" "<<x;')]
    for a,b in parts:
        assert s.count(a)==1
        s=s.replace(a,b)
    p=Path(td)/'direct'
    sp.run([os.getenv('CXX','c++'),'-std=c++17','-O3','-x','c++','-','-o',str(p)],input=s.encode(),check=True)
    return p
def diagnose(out,jobs=4):
    pending={int(r['seed']) for nm in ('existing','fresh') for r in reading(out/(nm+'-checked.csv')) if r['mode']=='signed3' and r['answer']=='OPEN'}
    todo=[p for p in list(instances())+list(fresh()) if p[0] in pending]
    assert len(todo)==len(pending)
    old={int(r['seed']):int(r['keys']) for r in reading(HOME/'reference/census.csv')}
    with TemporaryDirectory() as td:
        exe=direct(td);test=build(td,'check')
        def run(item):
            seed,n,f=item
            raw=f'{n} {len(f)} 0 4 {16*n*n} 1\n'+' '.join(str(l) for c in f for l in c)+'\n'
            ok,v,_,_,_,kept,_,*pr=sp.check_output([str(exe)],input=raw.encode()).strip().split(b' ',7)
            status='OPEN';k=''
            if ok==b'1':
                if kept==b'1':
                    k=pr[0].decode()
                    assert len(k)==n and set(k)<={'0','1'} and valid(f,vector(k))
                    status='SAT'
                else:
                    assert kept==b'0'
                    assert data(test,[(dict(q=0,nodes=int(v)),n,f,pr[0])])==['']
                    status='UNSAT'
                if seed in old:assert bool(old[seed])==(status=='SAT')
            return dict(seed=seed,n=n,sha256=digest(n,f),limit=16*n*n,nodes=int(v),answer=status,key=k),str(seed).encode()+b' '+(pr[0] if pr else b'OPEN')
        with ThreadPoolExecutor(jobs) as pool:res=list(pool.map(run,todo))
        save(out/'followup.csv',[x for x,t in res]);zipped(out/'followup.txt.gz',[t for x,t in res])
        print(Counter((int(x['seed'])//1000000,x['answer']) for x,t in res))
if __name__=='__main__':diagnose(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
