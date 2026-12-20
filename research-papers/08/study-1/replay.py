"""Replay only the fixed restricted-family experiments. Standard library + C++17."""
from pathlib import Path
import csv, hashlib, itertools as it, subprocess, sys, tempfile, zipfile
from io import StringIO

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "LockLab-Repair-Verification-Source.zip"
SHA = "d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0"
FIELDS = ("nodes splits single_repairs proof_checks proof_splits block_repairs "
          "guarded_repairs failed_trials probes captured_keys max_depth "
          "parity_equations signed_links binary_clauses").split()
MODES = ("standard", "pure-only", "off")
def holds(f, key):
    return all(any((key[abs(t)-1] == '1') == (t > 0) for t in c) for c in f)

def core(positive):
    f = [tuple(s*v for v in t) for t in it.combinations(range(1,6),3)
         for s in (1,-1) if not (positive and t==(1,2,3) and s==1)]
    assert [a for a in map(''.join, it.product('01',repeat=5)) if holds(f,a)] == (['00011'] if positive else [])
    return f

def instance(family, k, sat):
    if family == "disjoint":
        return 3*k, [(i,i+1,i+2) for i in range(1,3*k+1,3)]
    if family == "signed":
        # A sliding window, with a fixed polarity chosen for each variable.
        letters = [(-v if v % 5 == 0 else v) for v in range(1,k+3)]
        return k+2, [tuple(letters[j:j+3]) for j in range(k)]
    f = core(sat)
    if family == "connected":
        f.append((1,6,7))
        for j in range(k):
            f.extend(it.combinations([6,*range(8+40*j,48+40*j)],3))
        n = 7+40*k
        assert len(f)==len(set(f))==10660*k+21-int(sat)
        visited={1}
        for t in f:
            ids=set(map(abs,t))
            if not visited.isdisjoint(ids):
                visited.update(ids)
        assert len(visited)==n
    else:
        assert family=="repeated"
        for j in range(k):
            f.extend([(6+3*j,7+3*j,8+3*j)]*640)
        n = 5+3*k
    # A subset of the original clauses is UNSAT on the negative control.
    # On the positive control the core model extends with all other bits true.
    if sat:
        assert holds(f, "00011"+"1"*(n-5))
    return n,f

def cases(mode,backend,cap):
    if mode=="standard":
        for k in [1,2,4,8,16,32,cap//3]:
            yield "disjoint",k,True
        for k in [5,11,31,cap-2]:
            yield "signed",k,True
    for k in (range(1,(cap-7)//40+1) if mode=="standard" else [1]):
        for sat in ([False] if mode=="off" else [False,True]):
            yield "connected",k,sat
    if backend=="cpp":
        for k in ([1,2,3,4,5,6,7,8] if mode!="pure-only" else [8]):
            yield "repeated",k,False
        if mode=="standard":
            for sat in [False,True]:
                yield "repeated",(cap-5)//3,sat

def worker(root,mode,save):
    sys.path.insert(0,str(root))
    from solvers.scc.unified_scc import UnifiedSCC
    from solvers.scc.native_scc import NativeSCC
    out=StringIO()
    w=csv.writer(out,lineterminator="\n")
    w.writerow(["solver","policy","gate","family","k","variables","clauses","status",*FIELDS,"key"])
    for Solver,cap in [(UnifiedSCC,128),(NativeSCC,256)]:
        for backend in (["cpp","python"] if mode=="standard" else ["cpp"]):
            s=Solver(backend=backend)
            assert s.backend==backend
            for family,k,sat in cases(mode,backend,cap):
                n,f=instance(family,k,sat)
                assert n<=cap and len(f)<=100000
                assert all(len(set(map(abs,c)))==len(c)==3 for c in f)
                a=s.solve(n,f)
                v=a.get("work",a)
                assert "two_sat" not in a and v["nodes"]>=1
                assert a["status"]==("SAT" if sat else "UNSAT")
                if sat:
                    assert len(a["key"])==n and holds(f,a["key"])
                else:
                    assert a["key"] is None
                assert all(v[name]==0 for name in ("block_repairs","guarded_repairs","proof_splits","parity_equations","signed_links","binary_clauses"))
                if mode=="standard":
                    assert (v["nodes"],v["splits"])==(1,0)
                    if family in ("disjoint","signed"):
                        assert v["proof_checks"]==v["failed_trials"]==0
                        assert v["single_repairs"]<=min(n-3,len(f)-1)
                        if family=="disjoint":
                            assert v["single_repairs"]==k-1
                    else:
                        assert v["single_repairs"]==(38*k+2 if family=="connected" else k+1)
                        assert v["proof_checks"]==(5 if sat else 6)
                if mode=="pure-only":
                    assert v["single_repairs"]==(38*k+1 if family=="connected" else k)
                    assert v["proof_checks"]==0
                    if not sat:
                        assert v["nodes"]==3
                if mode=="off":
                    assert v["single_repairs"]==v["proof_checks"]==0
                    assert v["nodes"]==2*v["splits"]+1
                    if family=="connected": assert v["nodes"]>=2**(k+1)-1
                w.writerow([Solver.__name__,mode,backend,family,k,n,len(f),a["status"],*[v[q] for q in FIELDS],a["key"]])
            print(mode,backend,Solver.__name__,"passed",flush=True)
    save.write_text(out.getvalue())

def run():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    combined=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for mode in MODES:
            path=d/mode
            with zipfile.ZipFile(SOURCE) as z: z.extractall(path)
            if mode!="standard":
                for rel in ("benchmarks/unified/locklab.cpp","solvers/engine/solver/locklab.cpp"):
                    p=path/rel
                    if mode=="off":
                        before,after="&& try_repair(s,r)","&& false && try_repair(s,r)"
                    else:
                        before,after="if(i<0) return false;","if(i<0 || best>0) return false;"
                    text=p.read_text()
                    assert text.count(before)==1
                    p.write_text(text.replace(before,after))
            cmd=[sys.executable,"-IBS"]
            subprocess.run([*cmd,str(path/"solvers/scc/build_backend.py")],check=True)
            results=d/(mode+".csv")
            subprocess.run([*cmd,str(Path(__file__).resolve()),"--worker",str(path),mode,str(results)],check=True)
            lines=results.read_text().splitlines()
            combined.extend(lines[1:] if combined else lines)
    data="\n".join(combined)+"\n"
    checks={}
    for row in csv.DictReader(StringIO(data)):
        if row['policy']=='standard' and row['family']!='repeated':
            key=(row['solver'],row['family'],row['status'],row['k'])
            fields=tuple(row[q] for q in FIELDS+['key'])
            if row['gate']=='cpp':
                checks[key]=fields
            else:
                assert checks.pop(key)==fields
    assert not checks
    expected=HERE/"results.csv"
    if expected.is_file():
        assert expected.read_text()==data,"Snapshot mismatch"
        print("Matched all",len(combined)-1,"recorded decisions, counters and keys.")
    else:
        expected.write_text(data)
        print("Recorded",len(combined)-1,"decisions.")
if __name__=="__main__":
    if not __debug__: raise SystemExit("Run without -O so all checks execute.")
    if len(sys.argv)==5 and sys.argv[1]=="--worker":
        worker(Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
    else:
        assert len(sys.argv)==1
        run()
