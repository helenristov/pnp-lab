"""Exercise the Paper 09 S04-S06 changes using real checkers and fallback engines.

Run from repository root with python3 -BS solvers/scc/tests/verify_snapshots.py.
The deliberate mutations occur synchronously after capture, inside test hooks.
"""
from pathlib import Path
import sys
from itertools import product
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solvers.scc.native_scc import NativeSCC, _original_native
from solvers.scc.unified_scc import UnifiedSCC

def valid(answer, n, rows, sat):
    assert answer["status"] == ("SAT" if sat else "UNSAT"), answer
    key = answer["key"]
    if sat:
        assert len(key) == n and set(key) <= {"0", "1"}
        assert all(any((key[abs(x)-1]=="1") == (x>0) for x in r) for r in rows)
    else:
        assert key is None

def truth(rows):
    labels=sorted({abs(x) for r in rows for x in r})
    return any(all(any(d[abs(x)] == (x > 0) for x in r) for r in rows)
               for b in product((False,True), repeat=len(labels))
               for d in [dict(zip(labels,b))])

def fixture(n, name):
    a,b,c=1,n-1,n
    return {
        "binary-sat": [[a],[-a,b]],
        "binary-unsat": [[a],[-a]],
        "paired-sat": [[a,b,c],[a,b,-c],[-a]],
        "paired-unsat": [[a,b,c],[a,b,-c],[-a],[-b]],
        "fallback-sat": [[a,b,c],[-a],[-b]],
        "fallback-unsat": [[a,b,c],[-a],[-b],[-c]],
        "rewrite-sat": [[a,b,c],[-a,b],[a,-b],[-a],[-b]],
        "rewrite-unsat": [[a,b,c],[-a,b],[a,-b],[-a],[-b],[-c]]
    }[name]

def verify_outer():
    count, falls, decisions = 0, 0, 0
    for backend in ("python","cpp"):
        for cls,rewrite,widths in ((UnifiedSCC,False,(3,64,65,128)),
                                   (NativeSCC,False,(3,64,65,128,256)),
                                   (NativeSCC,True,(3,64,65,128,256))):
            solver=cls(backend=backend) if cls is UnifiedSCC else cls(rewrite,backend=backend)
            for n in widths:
                for name in ("binary-sat","binary-unsat","paired-sat","paired-unsat",
                             "fallback-sat","fallback-unsat","rewrite-sat","rewrite-unsat"):
                    for outer_tuple in (False,True):
                        for mutation in ("nested","outer") if not outer_tuple else ("nested",):
                            original=fixture(n,name)
                            saved=tuple(map(tuple,original))
                            sat=truth(saved)
                            source=tuple(original) if outer_tuple else original
                            checker=solver._checker.solve_certified
                            calls=[]
                            def hook(count_n,captured,**kw):
                                assert count_n==n
                                assert tuple(map(tuple,captured))==saved
                                assert captured is not source
                                if mutation=="nested":
                                    original[0][:]=[0]
                                else:
                                    original[:]=[[0]]
                                assert tuple(map(tuple,captured))==saved
                                answer=checker(count_n,captured,**kw)
                                calls.append(answer is None)
                                return answer
                            solver._checker.solve_certified=hook
                            try:
                                answer=solver.solve(n,source)
                            finally:
                                solver._checker.solve_certified=checker
                            valid(answer,n,saved,sat)
                            assert len(calls)==1
                            if name.startswith("fallback"):
                                assert calls[0]
                            falls+=int(calls[0]);count+=1
                            if not name.startswith("fallback"):
                                # Certified and declined helpers must capture independently.
                                raw=fixture(n,name); expect=tuple(map(tuple,raw))
                                def decision_hook(nn,cap,**kw):
                                    raw[0][:]=[0]
                                    assert tuple(map(tuple,cap))==expect
                                    return checker(nn,cap,**kw)
                                solver._checker.solve_certified=decision_hook
                                try:
                                    try: status=solver.decide_certified(n,raw)
                                    except ValueError:
                                        assert calls[0]
                                    else:
                                        assert status==("SAT" if sat else "UNSAT")
                                    decisions+=1
                                finally:
                                    solver._checker.solve_certified=checker
    print(f"Outer snapshots: {count} mutated solve calls ({falls} real fallbacks), {decisions} decision calls passed.")

def verify_fast():
    fast=_original_native(False)
    count=0
    for n in (3,64,65,128,256):
        for sat in (True,False):
            for is_list in (True,False):
                for method in ("pack","solve"):
                    rows=fixture(n,"fallback-sat" if sat else "fallback-unsat")
                    original=rows if is_list else tuple(rows)
                    stable=tuple(map(tuple,rows))
                    module=fast._prepare.__globals__["locklab"]
                    expected=list(module.pack(n,stable))
                    if is_list:
                        old=fast.fn
                        def hook(nn,captured,buf,count_n):
                            rows[:]=[[0]]
                            assert tuple(captured)==stable and count_n==len(stable)
                            return old(nn,captured,buf,count_n)
                        fast.fn=hook
                    else:
                        old=module.pack
                        def hook(nn,captured):
                            rows[0][:]=[0]
                            assert tuple(captured)==stable
                            return old(nn,captured)
                        module.pack=hook
                    try:
                        result=getattr(fast,method)(n,original)
                    finally:
                        if is_list: fast.fn=old
                        else: module.pack=old
                    if method=="pack": assert list(result)==expected
                    else: valid(result,n,stable,sat)
                    count+=1
    print(f"Fast snapshots: {count} mutated native-list and Python-tuple pack/solve calls passed.")

if __name__=="__main__":
    assert __debug__
    verify_outer()
    verify_fast()
