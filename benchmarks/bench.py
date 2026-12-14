"""Run all nine modes sequentially on one core in warmed, isolated workers (Linux)."""
import argparse,csv,hashlib,itertools,json,multiprocessing as mp,os,platform,random,resource
import shutil,subprocess,sys,tempfile,time
from pathlib import Path
from cases import DATA,inputs,csv_rows,digest,holds

LAB_REV='db30dd9bfb4ad1af097cf0f7d6a07a75da54368d'
ORDER_SEED=641213007
MODES=['direct','xor-direct','repairs','xor-repairs','minisat22','glucose42','cadical300','kissat404','cms']
TIMEOUT=1.0
LIMIT=1024*1024*1024
SRC=['proof-gaps/'+s for s in ('instances.py','reference.py','kernel.py','probe.py','pair_search.py','solve.py','fast.cpp')]
SRC+=['depth/'+s for s in ('locks12.py','parity_proof.py','baseline/locks.py','baseline/verify.py','baseline/search.py')]
def prepare(repo,root):
    sums={}
    for rel in SRC:
        path=repo/'experiments'/rel
        sums[rel]=digest(path.read_bytes())
        copy=root/rel
        copy.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,copy)
    cmd=['c++','-std=c++17','-O3','-shared','-fPIC','fast.cpp','-o','fast.so']
    subprocess.run(cmd,cwd=root/'proof-gaps',check=True)
    return dict(rev=LAB_REV,source_sha256=sums,compiler=subprocess.check_output(['c++','--version'],text=True).splitlines()[0],flags=cmd)
def adapter(name,root):
    if name in MODES[:4]:
        os.environ.pop('PURE_PYTHON',None)
        sys.path[:0]=[str(root/'proof-gaps'),str(root/'depth')]
        from solve import solve
        from kernel import LIB
        assert LIB is not None
        from parity_proof import equations,reduce_mask
        front=name.startswith('xor-')
        direct=name.endswith('direct')
        def lab(n,f):
            if front:
                # Same parity preprocessing as the earlier pilot. No non-CNF hints.
                rows=equations(f)
                if rows:
                    base={}
                    for j,(vs,bit,_) in enumerate(rows):
                        x=reduce_mask(sum(1<<(i-1) for i in vs),bit,1<<j,base)
                        if x[0]:base[x[0].bit_length()]=x
                        elif x[1]:return 'UNSAT',None,'xor'
                    word=0
                    for i,(mask,bit,_) in sorted(base.items()):
                        word|=(bit^((word&mask).bit_count()%2))<<(i-1)
                    key=f'{word:0{n}b}'[::-1]
                    if holds(f,key,n):return 'SAT',key,'xor'
            ans=solve(dict(n=n,rows=f,prefix=[]),direct=direct)
            return ans['status'],ans['key'],'fallback' if front else 'lab'
        return lab,'Note 07 with native P2'+(' and experimental Note 12 front end' if front else '')
    if name=='cms':
        import pycryptosat
        def run(n,f):
            s=pycryptosat.Solver(threads=1)
            s.add_clauses(f)
            yes,m=s.solve()
            if yes is None:return 'UNKNOWN',None,'external'
            if not yes:return 'UNSAT',None,'external'
            return 'SAT',''.join('1' if i<len(m) and m[i] else '0' for i in range(1,n+1)),'external'
        return run,'pycryptosat '+pycryptosat.__version__
    import pysat
    from pysat.solvers import Solver
    def run(n,f):
        with Solver(name=name,bootstrap_with=f) as s:
            yes=s.solve()
            if yes is None:return 'UNKNOWN',None,'external'
            if not yes:return 'UNSAT',None,'external'
            m=set(s.get_model())
            return 'SAT',''.join('1' if i in m else '0' for i in range(1,n+1)),'external'
    return run,'python-sat '+pysat.__version__+' '+name
def worker(pipe,name,root,core):
    try:
        os.sched_setaffinity(0,{core})
        resource.setrlimit(resource.RLIMIT_AS,(LIMIT,LIMIT))
        fn,version=adapter(name,root)
        # Warm up on unrelated toy instances of both truth values.
        for _ in range(3):
            f=[(1,2,3),(-1,-2,-3)]
            status,key,_=fn(3,f)
            assert status=='SAT' and holds(f,key,3)
            assert fn(3,list(itertools.product(*[(x,-x) for x in (1,2,3)])))[0]=='UNSAT'
        pipe.send(('ready',version))
        while (task:=pipe.recv()) is not None:
            n,f=task
            t=time.perf_counter_ns()
            status,key,path=fn(n,f)
            wall=time.perf_counter_ns()-t
            pipe.send(('ok',status,key,path,wall))
    except Exception:
        import traceback
        pipe.send(('error',traceback.format_exc()))
    finally:pipe.close()

def run(repo,out,root,reps,smoke):
    core=sorted(os.sched_getaffinity(0))[-1]
    env=dict(python=platform.python_version(),os=platform.platform(),core=core,timeout_s=TIMEOUT,
             limit_bytes=LIMIT,repeats=reps,order_seed=ORDER_SEED,versions={},smoke=smoke,
             cpu=next(x for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')).split(':',1)[1].strip(),
             **prepare(repo,root))
    env['code_sha256']={p.name:digest(p.read_bytes()) for p in [Path(__file__),Path(__file__).with_name('cases.py')]}
    cases=list(inputs())
    expected={r['case']:r['expected'] for r in csv_rows(DATA/'labels.csv')}
    if smoke:cases=[cases[i] for i in (0,12,1001,1003,2000,2001,2120,2121,2141,2143)]
    workers={}
    ctx=mp.get_context('spawn')
    def launch(name):
        l,r=ctx.Pipe()
        p=ctx.Process(target=worker,args=(r,name,root,core),daemon=True)
        p.start()
        r.close()
        workers[name]=(l,p)
        if not l.poll(40):raise RuntimeError('Startup failed '+name)
        status,info=l.recv()
        if status!='ready':raise RuntimeError(name+' '+info)
        env['versions'][name]=info
    def stop(name):
        l,p=workers.pop(name)
        if p.is_alive():
            try:l.send(None)
            except OSError:pass
            p.join(.05)
        if p.is_alive():p.kill()
        p.join()
        l.close()
    rng=random.Random(ORDER_SEED)
    start=time.time()
    try:
        for name in MODES:launch(name)
        (out/'environment.json').write_text(json.dumps(env,indent=2)+'\n')
        with (out/'runs.csv').open('w',newline='',encoding='ascii') as log:
            w=csv.writer(log,lineterminator='\n')
            w.writerow(['case','family','n','round','solver','expected','status','path','ns','key'])
            for rep in range(1,reps+1):
                order=list(range(len(cases)))
                rng.shuffle(order)
                for pos,idx in enumerate(order,1):
                    tag,family,n,f=cases[idx]
                    names=MODES.copy()
                    rng.shuffle(names)
                    for name in names:
                        l,p=workers[name]
                        l.send((n,f))
                        if not l.poll(TIMEOUT+.15):
                            stop(name)
                            launch(name)
                            status,key,path,ns='TIMEOUT',None,'cutoff',None
                        else:
                            msg=l.recv()
                            if msg[0]!='ok':raise RuntimeError((name,tag,msg))
                            _,status,key,path,ns=msg
                            if ns>TIMEOUT*1e9:status,key,path='TIMEOUT',None,'cutoff'
                        assert status in ('SAT','UNSAT','UNKNOWN','TIMEOUT')
                        if status in ('SAT','UNSAT'):
                            assert status==expected[tag],(name,tag,status)
                            if status=='SAT':assert holds(f,key,n),(name,tag,key)
                        w.writerow([tag,family,n,rep,name,expected[tag],status,path,ns,key])
                    if pos%400==0 or pos==len(cases):
                        log.flush()
                        print('round',rep,'done',pos,'elapsed',round(time.time()-start,1),flush=True)
    finally:
        for name in list(workers):stop(name)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--repeats',default=5,type=int)
    p.add_argument('--smoke',action='store_true')
    args=p.parse_args()
    assert __debug__ and args.repeats>=1
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as d:
        run(args.repo.resolve(),args.out,Path(d),args.repeats,args.smoke)
