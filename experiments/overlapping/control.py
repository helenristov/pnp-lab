"""Matched pivot ablation and single-key comparison, fresh formulas only.
The matched control keeps the product combiner and both recursive passes but
replaces the opposite-sign weights of neighbours by their two-sign mean.
The decision comparison uses q=0 and early stopping with the original cap."""
from diagnostic import *
def run(out,jobs):
    full=list(fresh())
    runs={int(v['seed']):v for v in reading(out/'fresh-checked.csv') if v['mode']=='signed3'}
    answers={int(v['seed']):v['answer'] for v in reading(out/'followup.csv')}
    with TemporaryDirectory() as td:
        s=(HOME/'branches.cpp').read_text()
        assert s.count('bool polarized=mode>=3;')==1
        s=s.replace('bool polarized=mode>=3;','bool polarized=false;')
        ex=Path(td)/'control'
        sp.run([os.getenv("CXX","c++"),'-std=c++17','-O3','-x','c++','-','-o',str(ex)],input=s.encode(),check=True)
        dx=direct(td);cx=build(td,'check')
        def test(spec):
            row,p=spec;seed,n,f=row
            base=runs[seed];h=digest(n,f)
            assert base['sha256']==h
            label=answers.get(seed,base['answer'])
            assert label in ('SAT','UNSAT')
            tag,md=[('cover','mean3'),('decision','count'),('decision','signed3')][p]
            key='';keys='';status='OPEN';q=qbits(n,f) if p==0 else 0
            if p==0:
                (r,t),=trial(ex,row,[4])
                v=r['nodes']
                if r['complete']:
                    line,=data(cx,[(r,n,f,t)])
                    a=verify_cubes(n,f,line.split(),q)
                    key=a['key'];keys=a['keys'];status=a['answer']
                    if base['keys']!='':assert int(base['keys'])==keys
            else:
                raw=f'{n} {len(f)} 0 {0 if p==1 else 4} {n*n} 1\n'+' '.join(str(l) for c in f for l in c)+'\n'
                ok,v,_,_,_,kept,_,*pr=sp.check_output([str(dx)],input=raw.encode()).strip().split(b' ',7)
                v=int(v);t=pr[0] if pr else b'OPEN'
                if ok==b'1':
                    if kept==b'1':
                        key=t.decode()
                        assert len(key)==n and set(key)<={'0','1'} and valid(f,vector(key))
                        status='SAT'
                    else:
                        assert kept==b'0' and data(cx,[(dict(q=0,nodes=v),n,f,t)])==['']
                        status='UNSAT'
            if status!='OPEN':assert status==label
            else:assert t==b'OPEN' and v==n*n
            return dict(seed=seed,n=n,sha256=h,task=tag,mode=md,nodes=v,answer=status,label=label,keys=keys,key=key),f'{seed} {tag} {md} '.encode()+t
        with ThreadPoolExecutor(jobs) as pool:res=list(pool.map(test,[(row,p) for row in full for p in range(3)]))
        save(out/'controls.csv',[x for x,t in res]);zipped(out/'controls.txt.gz',[t for x,t in res])
        print(Counter((x['mode'],x['answer']) for x,t in res))
if __name__=='__main__':run(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
