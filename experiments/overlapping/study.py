"""All selectors receive only (n, clauses, q, budget). Deterministic search records.
Timing is collected separately. Run the scripts from the extracted folder."""
from instances import *
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp
import os,sys
MODES=['count','balance','unsigned2','signed2','signed3']
def fresh():
    for n in (96,128,160,192,224,256):
        for i in range(24):
            seed=19000000+n*100+i
            rng=Random(seed)
            f=[tuple(v*rng.choice((1,-1)) for v in rng.sample(range(1,n+1),3)) for _ in range((426*n+50)//100)]
            yield seed,n,f
def build(where,name):
    p=Path(where)/name
    sp.run([os.getenv('CXX','c++'),'-std=c++17','-O3','-Wall','-Wextra',str(HOME/(name+'.cpp')),'-o',str(p)],check=True)
    return p
def qbits(n,f):return (len(dimacs(n,f))*8).bit_length()-1
def payload(n,f,modes,proof=True,limit=None):
    q=min(n,qbits(n,f));lim=limit or n*n
    rows=' '.join(str(y) for c in f for y in c)+'\n'
    return ''.join(f'{n} {len(f)} {q} {k} {lim} {int(proof)}\n'+rows for k in modes).encode()
def trial(exe,row,modes,limit=None):
    seed,n,f=row; raw=sp.check_output([str(exe)],input=payload(n,f,modes,limit=limit))
    ret=[]
    for k,line in zip(modes,raw.splitlines(),strict=True):
        ok,nodes,reads,second,watched,leaves,ns,*pr=line.split(b' ',7)
        stats=dict(seed=seed,n=n,N=8*len(dimacs(n,f)),sha256=digest(n,f),q=min(n,qbits(n,f)),mode=MODES[k],complete=int(ok),nodes=int(nodes),row_scans=int(reads),extra_scans=int(second),pair_checks=int(watched),leaves_visited=int(leaves))
        tree=pr[0] if pr else b'OPEN'
        assert bool(int(ok))==bool(pr)
        ret.append((stats,tree))
    return ret
def collect(out,name,items,modes,workers=4,limit=None):
    out.mkdir(exist_ok=True,parents=True)
    stats=[]
    with TemporaryDirectory() as temp:
        exe=build(temp,'branches')
        def make(row):return trial(exe,row,modes,limit)
        def records():
            with ThreadPoolExecutor(workers) as pool:
                for group in pool.map(make,items):
                    for a,b in group:
                        stats.append(a)
                        if a['seed']%100==0 or a['seed']==17012809:print(a['seed'],a['mode'],a['complete'],a['nodes'],flush=True)
                        yield f"{a['seed']} {a['mode']} ".encode()+b
        zipped(out/(name+'-trees.txt.gz'),records())
    save(out/(name+'-runs.csv'),stats)
    for mode in modes:
        s=[a for a in stats if a['mode']==MODES[mode]]
        print(name,MODES[mode],sum(a['complete'] for a in s),len(s),sum(a['nodes'] for a in s),flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    command=sys.argv[1];out=Path(sys.argv[2])
    jobs=int(sys.argv[3]) if len(sys.argv)>3 else 4
    if command=='existing':collect(out,command,instances(),range(5),jobs)
    elif command=='fresh':collect(out,command,fresh(),[0,3,4],jobs)
    else:raise ValueError(command)
