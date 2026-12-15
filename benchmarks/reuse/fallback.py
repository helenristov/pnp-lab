"""Additional fallback correctness controls. Outside the timed study."""
import sys,tempfile,argparse
from pathlib import Path
import compare as c


def dense(bounds,k):
    # In each quartet all four dials must agree. Each extra clause is true
    # regardless of x. The graph nevertheless contains a clique of size 2k.
    n,f=bounds.make(k,True)
    for i in range(k):
        a=7+4*i
        for j in range(i+1,k):
            b=7+4*j
            for x in (b,b+1):
                f.append((a,-(a+1),x))
    return n,f


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    a=p.parse_args()
    src=a.repo.resolve()/'benchmarks/unified'
    for file,h in c.CHECK.items():assert c.sha256((src/file).read_bytes()).hexdigest()==h
    sys.path.insert(0,str(src))
    import bounds,locklab
    with tempfile.TemporaryDirectory() as tmp:
        U=locklab.Solver()
        P=c.pilot(src,Path(tmp),c.LIMIT)
        for k in (10,12):
            n,f=dense(bounds,k)
            blocks=c.fold.solve(n,f)
            u=U.solve(n,f)
            a,route=c.hybrid(U,P,n,f)
            assert blocks['status']=='OUTSIDE' and blocks['cap']<2*k-2
            assert bounds.rewrite(n,f)[0]==bounds.make(0)[1]
            assert u['status']==a['status']=='UNSAT' and route=='restart'
            print(n,'dials',len(f),'clauses',u['work']['splits'],'main splits',blocks['status'],route,a['status'])
