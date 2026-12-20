"""Supplement. Replay the published Note 13 panels that actually require splitting."""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import require, truth_table, valid, paired, SOURCE

def run(root):
    sys.path.insert(0, str(root))
    from solvers.scc.unified_scc import UnifiedSCC
    from solvers.scc.native_scc import NativeSCC
    # Use make() from the unchanged published family generator.
    sys.path.insert(0, str(root/"solvers/engine/solver"))
    sys.path.insert(0, str(root/"solvers/engine"))
    from bounds import make
    records = []
    for name,cls,kwargs in [("Unified-SCC",UnifiedSCC,{}),("Native-SCC",NativeSCC,{}),
                            ("Native-SCC+rewrite",NativeSCC,dict(rewrite=True))]:
        for backend in ("python","cpp"):
            solver=cls(backend=backend,**kwargs)
            for k,connected in product((3,4,8,12),(False,True)):
                n,original = make(k,connected)
                require(original[:20]==paired(range(1,6),1023), "missing core")
                require(truth_table(original[:20])==(5,0), "core should be contradictory")
                require(original[0]==(1,2,3), "wrong deleted clause")
                for drop in (0,1):
                    rows=original[drop:]
                    expected="SAT" if drop else "UNSAT"
                    if drop:
                        require(valid(n,rows,"00011"+"0"*(n-5)), "bad control witness")
                    answer=solver.solve(n,rows)
                    work=answer.get("work",answer)
                    require("two_sat" not in answer and answer["status"]==expected,
                            (k,connected,drop,name,backend))
                    require(valid(n,rows,answer["key"]) if drop else answer["key"] is None,
                            "invalid answer key")
                    records.append(dict(solver=name,backend=backend,groups=k,
                                   connected=int(connected),drop_first=drop,n=n,m=len(rows),
                                   expected=expected,actual=answer["status"],key=answer["key"],
                                   nodes=work["nodes"],splits=work["splits"],
                                   depth=work["max_depth"]))
            print(name,backend,"passed",flush=True)
    require(len(records)==96,"case count")
    with open("branches.csv","w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=records[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(records)

if __name__ == "__main__":
    archive=Path(sys.argv[1])
    require(sha256(archive.read_bytes()).hexdigest()==SOURCE,"Wrong bundle")
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        with ZipFile(archive) as src:
            src.extractall(root)
        subprocess.run([sys.executable,"-IBS",str(root/"solvers/scc/build_backend.py")],check=True)
        run(root)
