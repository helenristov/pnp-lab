import csv, hashlib, json, os, random, signal, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'unified-256-rewrite'))
from adapter import Adapter

def cases():
    r=random.Random(270031)
    for family in ('cycle','wheel'):
        for i in range(40):
            k=60+4*i if family=='cycle' else 30+i
            n=k if family=='cycle' else 3*(k+1)
            ids=list(range(1,n+1))
            r.shuffle(ids)
            f=[]
            if family=='cycle':
                for j,a in enumerate(ids):
                    b=ids[j+1] if j+1<n else -ids[0]
                    f.extend([[-a,b],[a,-b]])
                for _ in range(n//4):
                    f.append([x*r.choice([-1,1]) for x in r.sample(ids,3)])
                label='UNSAT'
            else:
                vs=[ids[j:j+3] for j in range(0,n,3)]
                for v in vs:
                    f.append(v)
                    f.extend([[-v[a],-v[b]] for a,b in [(0,1),(0,2),(1,2)]])
                for j in range(k):
                    for w in (vs[(j+1)%k],vs[-1]):
                        f.extend([[-a,-b] for a,b in zip(vs[j],w)])
                label='SAT' if k%2==0 else 'UNSAT'
            r.shuffle(f)
            yield family,k,n,f,label

def call(engine,n,f,flag):
    rd,wr=os.pipe()
    pid=os.fork()
    if not pid:
        os.close(rd)
        signal.signal(signal.SIGPROF,signal.SIG_DFL)
        signal.setitimer(signal.ITIMER_PROF,1)
        start=time.perf_counter_ns()
        result=engine.solve(n,f,flag)
        dt=time.perf_counter_ns()-start
        signal.setitimer(signal.ITIMER_PROF,0)
        os.write(wr,json.dumps([result['status'],dt,result['merges'],result['splits']]).encode())
        os._exit(0)
    os.close(wr)
    _,s=os.waitpid(pid,0)
    data=os.read(rd,4096)
    os.close(rd)
    if os.waitstatus_to_exitcode(s)==-signal.SIGPROF:return ['timeout',2000000000,'','']
    if s:raise RuntimeError(s)
    out=json.loads(data)
    return out

if __name__=='__main__':
    engine=Adapter()
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('family size variables sha256 expected rewrite result cost_ns merges splits'.split())
    for i,(family,k,n,f,label) in enumerate(cases()):
        digest=hashlib.sha256(json.dumps(f).encode()).hexdigest()
        for flag in [i%2,1-i%2]:
            row=call(engine,n,f,flag)
            if row[0] not in [label,'timeout']:raise ValueError(row)
            out.writerow([family,k,n,digest,label,flag,*row])
