"""Paper 07. Replay the two public solvers on finite independent truth tables.
Run with python3 -IBS check.py /path/to/LockLab-Repair-Verification-Source.zip
No packages beyond a supported CPython, its headers and g++ are needed.
"""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

COMMIT = "476670a17efd81ee4e2e1e8d944432db8da66141"
SOURCE = "d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0"

def require(ok, detail):
    if not ok:
        raise AssertionError(detail)

def truth_table(rows):
    # The test panels have at most 13 occurring variables, even at n=256.
    support = sorted({abs(x) for row in rows for x in row})
    require(len(support) <= 13, "Fixture unexpectedly large")
    # Duplicate whole rows have the same truth function.
    distinct = set(map(tuple, rows))
    models = 0
    for word in product((False, True), repeat=len(support)):
        value = dict(zip(support, word))
        models += all(any(value[abs(x)] == (x > 0) for x in row)
                      for row in distinct)
    return len(support), models

def valid(n, rows, key):
    return (isinstance(key, str) and len(key) == n and set(key) <= set("01")
            and all(any(key[abs(x)-1] == ("1" if x > 0 else "0")
                        for x in row) for row in rows))

def paired(labels, mask):
    return [tuple(s*x for x in r)
            for j, r in enumerate(combinations(labels, 3))
            if mask & (1 << j) for s in (1, -1)]

def panels(root):
    for c in json.loads((root / "research-papers/06/checks/cases.json").read_text()):
        yield "paper06", c["id"], c["n"], c["clauses"]
    for mask in range(1024):
        rows = paired(range(1, 6), mask)
        yield "paired", f"p{mask:04}", 5, rows if mask & 1 else tuple(rows)
    signed = list(product([1, -1], [2, -2], [3, -3]))
    for mask in range(256):
        yield "signed", f"s{mask:03}", 3, [r for i, r in enumerate(signed) if (mask >> i) & 1]
    # Reproduce solvers/engine/bounds.py, make(k, connected) from the pinned tree.
    # Delete one original row at a time for controls. No solver code generates
    # or labels these fixtures. Truth tables also check the original four cases.
    for k, connected in product((1, 2), (False, True)):
        rows = paired(range(1, 6), 1023)
        for j in range(k):
            a=6+4*j
            b,c,d=a+1,a+2,a+3
            for u,v,w in [(a,b,c),(a,c,d),(a,d,b)]:
                rows.extend((u*s,-v*s,w*t) for s,t in product((1,-1), repeat=2))
            if connected:
                rows.append((b,-c,1 if not j else b-4))
        for drop in range(21):
            edited = rows[:drop]+rows[drop+1:] if drop<20 else rows[:]
            yield "note13", f"k{k}-{int(connected)}-{drop}", 5+4*k, edited
    for label, n, rows in [
        ("zero", 0, []), ("false", 0, [()]),
        ("binary-repeats", 2, [(1, 1), (-2, 2)]),
        ("direct", 3, [(1, 2, 3), (-3, 2, 1)]),
        ("entail", 3, [(1,), (1, 2, 3)]),
        ("false-base", 3, [(1,), (-1,), (1, 2, 3)]),
        ("mixed-fail", 3, [(-1,), (-2,), (-3,), (1, 2, 3)]),
        ("lift", 5, [(1, 2), (-1, -2), (3, 4, 5)]),
        ("odd-cycle", 6, [(a*s, b*s) for a,b in ((1,2),(2,3),(3,1))
                          for s in (1,-1)] + [(4,5,6)]),
    ]:
        yield "control", label, n, rows

def boundary(limit):
    for n in [64, 65, 128, 129, 192, 193, 256]:
        if n > limit:
            continue
        labels = [1, 2, 3, n-1, n]
        for mask in (1022, 1023):
            yield "boundary", f"b{n}-{mask}", n, paired(labels, mask)
        yield "boundary", f"force{n}", n, [(-1,), (-2,), (n, 1, 2)]
    rows = paired([1, 64, 65, limit-1, limit], 1023)
    yield "boundary", "row-limit-unsat", limit, rows*5000
    yield "boundary", "row-limit-sat", limit, [(1, 64, limit)]*100000
    yield "boundary", "last-parent", limit, [(1, 64, limit)]*99999+[(1, 64, -limit)]

def must_decline(call, msg):
    try:
        call()
    except ValueError:
        return
    raise AssertionError(msg)

def check(root):
    sys.path.insert(0, str(root))
    from solvers.scc.unified_scc import UnifiedSCC
    from solvers.scc.native_scc import NativeSCC
    setups = [("Unified-SCC", 128, UnifiedSCC, {}),
              ("Native-SCC", 256, NativeSCC, {}),
              ("Native-SCC+rewrite", 256, NativeSCC, {"rewrite":True})]
    log, summary, observations = [], {}, {}
    base = list(panels(root))
    require(len(base) == 1537, len(base))
    oracles = {}
    for name, limit, cls, kw in setups:
        for backend in ("python","cpp"):
            solver = cls(backend=backend, **kw)
            counts = {}
            for group, tag, n, rows in base+list(boundary(limit)):
                original = tuple(map(tuple, rows))
                identity = (group,tag,n,limit if group=="boundary" else 0)
                if identity not in oracles:
                    oracles[identity] = truth_table(rows)
                used, models = oracles[identity]
                expect = "SAT" if models else "UNSAT"
                if group == "paired":
                    require((models > 0) == (tag != "p1023"), identity)
                result = solver.solve(n, rows)
                msg = (name,backend,group,tag,n)
                require(original == tuple(map(tuple, rows)), ("input mutated",msg))
                require(result["status"] == expect, ("status",msg))
                key = result["key"]
                require(valid(n,rows,key) if models else key is None, ("key",msg))
                path = ("fallback" if "two_sat" not in result else
                        result.get("coverage",{}).get("method","binary"))
                if group=="paired" and tag!="p0000":
                    require(path=="fallback", ("unexpected certificate",msg))
                if group=="note13":
                    require(path=="fallback" and (models==0)==tag.endswith("-20"), msg)
                if group=="boundary":
                    require(path==("direct" if tag=="last-parent" else "fallback"), msg)
                if group!="boundary":
                    if path=="fallback":
                        must_decline(lambda: solver.decide_certified(n,rows),msg)
                    else:
                        require(solver.decide_certified(n,rows)==expect, msg)
                require(observations.setdefault(identity,(path,expect))==(path,expect),msg)
                work = result.get("work",result)
                details = {k:work[k] for k in (
                    "nodes","splits","single_repairs","block_repairs","guarded_repairs",
                    "failed_trials","common_units","signed_links","algebra_conflicts",
                    "proof_checks","proof_splits","captured_keys")}
                repairs = sum(v for k,v in details.items() if k.endswith("_repairs"))
                log.append(dict(solver=name,backend=backend,panel=group,id=tag,n=n,m=len(rows),
                                occurring=used,models_on_occurring_bits=models,
                                path=path,expected=expect,actual=result["status"],key=key,**details))
                counter=counts.setdefault(group,Counter())
                counter["calls"]+=1
                counter[path+"_"+expect]+=1
                counter["split_runs"]+=int(work["splits"]>0)
                counter["repair_runs"]+=int(repairs>0)
                counter["repairs"]+=repairs
            must_decline(lambda: solver.solve(3,[(1,1,2)]),(name,backend,"invalid"))
            must_decline(lambda: solver.solve(limit+1,[(1,2,3)]),(name,backend,"outside"))
            summary[name+"/"+backend]=counts
            print(name,backend,len(log),"cumulative calls passed",flush=True)
    report=dict(commit=COMMIT,source_sha256=SOURCE,python=platform.python_version(),
                compiler=subprocess.check_output(["g++","--version"],text=True).splitlines()[0],
                machine=platform.machine(),system=platform.system(),solve_calls=len(log),
                witness_checks=sum(bool(r["expected"]=="SAT") for r in log),
                counts=summary)
    with Path("observations.csv").open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=log[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(log)
    Path("summary.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("All statuses, SAT witnesses, expected declines and input checks passed.")

if __name__ == "__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python3 -IBS check.py LockLab-Repair-Verification-Source.zip")
    source=Path(sys.argv[1])
    require(sha256(source.read_bytes()).hexdigest()==SOURCE,"Wrong Paper 06 source bundle")
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        with ZipFile(source) as arc:
            arc.extractall(root)
        subprocess.run([sys.executable,"-IBS",str(root/"solvers/scc/build_backend.py")],check=True)
        check(root)
