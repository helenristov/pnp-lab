from instances import *
import subprocess as sp, os, sys
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
def check(out,jobs=4):
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/"verify"
        sp.run([os.getenv("CXX","c++"),"-O3","-std=c++17","-Wall","-Wextra",str(HOME/"verify.cpp"),"-o",str(exe)],check=True)
        def run(args):
            (seed,n,f),raw,old=args
            idcode,tree=raw.split(b' ',1)
            assert int(idcode)==seed==int(old['seed']) and digest(n,f)==old['sha256']
            assert not tree.startswith(b'OPEN')
            lines=sp.check_output([str(exe)],input=dimacs(n,f)+tree).decode().splitlines()
            nodes,hits,count,d=map(int,lines[0].split())
            status='SAT' if count else 'UNSAT'
            assert old['direct'] in [status,'OPEN'] and old['probe'] in [status,'OPEN']
            if count:
                assert len(lines)==d+2 and count<=(1<<d) and count>=d+1
                assert all(any((lines[1][abs(z)-1]=='1')==(z>0) for z in c) for c in f)
            if n>=224: print(seed,status,nodes,count,d,flush=True)
            return dict(seed=seed,n=n,m=len(f),status=status,nodes=nodes,reused_nodes=hits,keys=count,dim=d if count else '',key=lines[1] if count else '',basis=lines[2:])
        with ThreadPoolExecutor(jobs) as pool:
            res=list(pool.map(run,zip(instances(),unpack(out/'trees.txt.gz'),reading(DATA/'note17-budget.csv'),strict=True)))
        zipped(out/'hulls.jsonl.gz',(json.dumps(x,separators=(',',':')).encode() for x in res))
        print('Verified all',len(res),'covering trees')
if __name__=='__main__':
    if not __debug__: raise SystemExit("Run with assertions enabled")
    check(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
