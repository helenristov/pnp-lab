"""Paired warm-call benchmark for the public callers before and after S04-S06.

python3 -BS solvers/scc/tests/compare_snapshots.py --baseline /path/to/old/checkout
Build the optional C++ backend in both checkouts first. The two worker processes
remain alive and run one at a time; compilation is excluded. CSV on stdout.
"""
import argparse,csv,json,os,subprocess,sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def workloads(root):
    sys.path.insert(0,str(root))
    from solvers.scc._scc_common import read_dimacs
    def examples(name):
        return read_dimacs(root/"solvers"/"scc"/"examples"/(name+".cnf"))
    return {
        "tiny-binary-sat":(3,[(1,),(-1,2),(-2,-3)],"SAT",500),
        "tiny-binary-unsat":(2,[(1,),(-1,)],"UNSAT",500),
        "binary-118":(*examples("connected-w7-k16"),"UNSAT",100),
        "direct-69":(*examples("chain16-strict"),"UNSAT",100),
        "implication":(*examples("implication"),"SAT",250),
        "binary-100k":(2,[(1,2)]*100000,"SAT",2),
        "fallback-3-sat":(3,[(1,2,3),(-1,),(-2,)],"SAT",500),
        "fallback-64-unsat":(64,[(1,63,64),(-1,),(-63,),(-64,)],"UNSAT",500),
        "fallback-128-unsat":(128,[(1,65,128),(-1,),(-65,),(-128,)],"UNSAT",500),
        "fallback-1000-rows":(64,[(1,63,64)]*997+[(-1,),(-63,),(-64,)],"UNSAT",40),
        "fallback-256-unsat":(256,[(1,129,256),(-1,),(-129,),(-256,)],"UNSAT",500),
    }

def worker(root):
    cases=workloads(root)
    from solvers.scc.native_scc import NativeSCC, _original_native
    from solvers.scc.unified_scc import UnifiedSCC
    solvers={}
    def valid(answer,n,rows,status):
        assert answer["status"]==status,(answer["status"],status)
        key=answer["key"]
        if status=="SAT":
            assert len(key)==n and set(key)<={"0","1"}
            assert all(any((key[abs(x)-1]=="1")==(x>0) for x in r) for r in rows)
        else: assert key is None
    for line in sys.stdin:
        config,backend,name,phase=json.loads(line)
        n,rows,status,count=cases[name]
        if (config,backend) not in solvers:
            solvers[config,backend]=(_original_native(False) if config=="Fast" else UnifiedSCC(backend=backend) if config=="Unified" else NativeSCC(config=="Rewrite",backend=backend))
        s=solvers[config,backend]
        if phase=="warm":
            result=s.solve(n,rows);valid(result,n,rows,status)
            # Warm the interpreter, all lazy native engines and the selected width.
            result=s.solve(n,rows)
            t=0
        else:
            start=perf_counter_ns()
            for _ in range(count):
                result=s.solve(n,rows)
                assert result["status"]==status
            t=(perf_counter_ns()-start)/count
            valid(result,n,rows,status)
        route=result.get("coverage",{}).get("method") or ("binary" if "two_sat" in result else "fallback")
        print(json.dumps([t,route,result.get("work",result)["nodes"],status,count]),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",type=Path)
    p.add_argument("--worker",type=Path)
    p.add_argument("--trials",type=int,default=7)
    p.add_argument("--cpu",type=int,help="Pin both subprocesses to this available CPU; default is the lowest available CPU on Linux.")
    args=p.parse_args()
    if args.worker: return worker(args.worker)
    assert args.baseline and args.trials>=3
    if hasattr(os,"sched_getaffinity") and hasattr(os,"sched_setaffinity"):
        cpu=min(os.sched_getaffinity(0)) if args.cpu is None else args.cpu
        os.sched_setaffinity(0,{cpu})
        print("Pinned to CPU",cpu,file=sys.stderr,flush=True)
    elif args.cpu is not None:
        raise SystemExit("CPU affinity unavailable")
    commands=[subprocess.Popen([sys.executable,"-BS",str(Path(__file__).resolve()),"--worker",str(root.resolve())],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
              for root in (args.baseline,ROOT)]
    def run(i,cmd):
        w=commands[i]
        w.stdin.write(json.dumps(cmd)+"\n");w.stdin.flush()
        line=w.stdout.readline()
        assert line, f"Worker {i} stopped"
        return json.loads(line)
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["solver","backend","fixture","route","nodes","status","calls_per_trial","trial","baseline_ns","snapshot_ns"])
    try:
        for config in ("Unified","Native","Rewrite","Fast"):
            for backend in (("native",) if config=="Fast" else ("cpp","python")):
                for name in workloads(ROOT):
                    if config=="Unified" and name=="fallback-256-unsat":continue
                    if config=="Fast" and name not in ("tiny-binary-sat","tiny-binary-unsat","fallback-3-sat","fallback-64-unsat","fallback-128-unsat","fallback-1000-rows","fallback-256-unsat"):continue
                    cmd=[config,backend,name,"warm"]
                    a,b=run(0,cmd),run(1,cmd)
                    assert a[1:]==b[1:],(cmd,a,b)
                    cmd[-1]="time"
                    for trial in range(args.trials):
                        samples={}
                        for i in (trial%2,1-trial%2):samples[i]=run(i,cmd)
                        a,b=samples[0],samples[1]
                        assert a[1:]==b[1:]
                        writer.writerow([config,backend,name,*a[1:],trial+1,round(a[0]),round(b[0])])
                        sys.stdout.flush()
                    print(config,backend,name,flush=True,file=sys.stderr)
    finally:
        for w in commands:
            w.stdin.close()
        for w in commands:
            assert w.wait()==0

if __name__=="__main__":
    assert __debug__
    main()
