"""Single-process, paired timing of cover discovery. Saves separate logs.
Includes data-structure setup and building the tree, excludes parsing, serialization,
independent proof checking and enumeration of residual assignments."""
from study import *
import time,platform
from statistics import median
def permute(n,f,r):
    perm=[0]+[v*r.choice((-1,1)) for v in r.sample(range(1,n+1),n)]
    g=[tuple(perm[abs(y)]*(1 if y>0 else -1) for y in r.sample(c,3)) for c in r.sample(f,len(f))]
    return g
def sample(out,reps=1):
    out.mkdir(exist_ok=True,parents=True)
    if hasattr(os,'sched_getaffinity'):
        cpus=os.sched_getaffinity(0)
        os.sched_setaffinity(0,{max(cpus)})
    else:cpus=[]
    info=dict(source=sha256((HOME/'branches.cpp').read_bytes()).hexdigest(),reps=reps,
        python=sys.version.split()[0],system=platform.system(),arch=platform.machine(),
        cpu=next((s.strip().split(':')[-1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')),'unknown') if Path('/proc/cpuinfo').is_file() else 'unknown',
        pinned_core=max(cpus) if cpus else None,
        compiler=sp.check_output([os.getenv("CXX","c++"),'--version']).decode().splitlines()[0],flags='-std=c++17 -O3 -Wall -Wextra')
    rng=Random(19112809)
    records=[]
    with TemporaryDirectory() as td:
        exe=build(td,'branches')
        def chunk(family,group):
            order=[];blobs=[]
            for id,n,f in group:
                modes=rng.sample([0,4],2)
                blobs.append(payload(n,f,modes,proof=False))
                for j,k in enumerate(modes):
                    order.append(dict(family=family,case=id,n=n,sha256=digest(n,f),mode=MODES[k],position=j+1))
            output=sp.check_output([str(exe)],input=b''.join(blobs))
            for line,r in zip(output.splitlines(),order,strict=True):
                ok,v,rows,extra,adj,leaves,ns=map(int,line.split())
                records.append(dict(**r,complete=ok,nodes=v,scan=rows,extra=extra,pairs=adj,leaves=leaves,ns=ns))
        seed,n,frm=next(x for x in instances() if x[0]==17012809)
        chunk('warm',[(i,n,frm) for i in range(4)])
        records.clear()
        chunk('same',[(i,n,frm) for i in range(31)])
        chunk('permuted',[(i,n,permute(n,frm,rng)) for i in range(48)])
        for rep in range(reps):
            f=list(fresh());rng.shuffle(f)
            for i in range(0,len(f),12):
                chunk('fresh'+str(rep),f[i:i+12])
                print('timed',i+12,flush=True)
    save(out/'timings.csv',records)
    (out/'machine.json').write_text(json.dumps(info,indent=2)+'\n')
    for family in sorted(set(r['family'] for r in records)):
        u=[r for r in records if r['family']==family and r['mode']=='count']
        v=[r for r in records if r['family']==family and r['mode']=='signed3']
        assert all(a['case']==b['case'] for a,b in zip(u,v,strict=True))
        both=[(a,b) for a,b in zip(u,v) if a['complete'] and b['complete']]
        print(family,len(u),len(both),'wins if both',sum(a['ns']>b['ns'] for a,b in both),'med ms if both',*[round(median(p[j]['ns'] for p in both)/1e6,4) for j in range(2)],'paired speed ratio if both',round(median(a['ns']/b['ns'] for a,b in both),4),'total ms',*[round(sum(r['ns'] for r in s)/1e6,2) for s in [u,v]])
if __name__=='__main__':sample(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 1)
