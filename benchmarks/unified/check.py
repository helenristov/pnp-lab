"""Check Note 13 from the checkout. Only --replay needs a C++ compiler."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from bounds import make, rewrite
from controls import little
from history import history
from locklab import HOME, read, satisfies

ROOT = HOME.parents[1]
DATA = HOME / "results"


def records(path):
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def demonstration():
    for disagree, name in enumerate(("possible", "impossible")):
        n,f = read(HOME / "examples" / (name+".cnf"))
        assert n==5 and f==little(disagree)
        keys = [w for w in map("".join,product("01",repeat=5)) if satisfies(f,w)]
        assert len(keys)==(0 if disagree else 4)
        print("Parity requires x3 != x4. Links require x3", "==" if disagree else "!=", "x4.")
        print("Verified keys among all 32 assignments", ", ".join(keys) or "none")
    n,f = make(16, connected=True)
    reduced,rep = rewrite(n,f)
    assert reduced == make(0)[1] and rep is not None
    assert not any(satisfies(reduced,w) for w in map("".join,product("01",repeat=5)))
    print(f"Substitution reduces the connected {n}-dial example from {len(f)} to {len(reduced)} clauses.")
    print("Only five dials remain in the clauses. Their 32 assignments all fail.")


def study():
    demonstration()
    stress = records(DATA/"stress.csv")
    assert len(stress)==34
    for row,(connected,k) in zip(stress,product((False,True),range(17)),strict=True):
        assert row["layout"] == ("linked" if connected else "separate")
        n,f = make(k,connected)
        assert rewrite(n,f)[0] == make(0)[1]
        count = (2**k-1) if k>=3 else 0
        fields = "groups n m splits nodes remaining_dials remaining_clauses new_splits new_nodes".split()
        assert [int(row[v]) for v in fields] == [k,n,len(f),count,2*count+1,5,20,0,1]
        assert row["status"] == "UNSAT"
    env = json.loads((DATA/"environment.json").read_text())
    for name,expected in env["sha256"].items():
        file = HOME/name if (HOME/name).exists() else HOME.parent/name
        assert sha256(file.read_bytes()).hexdigest()==expected,name
    log = iter(records(DATA/"history.csv"))
    totals = Counter()
    for name,note,subset,n,f,truth in history(ROOT):
        for mode in ("restart","links","unified"):
            row = next(log)
            assert [row[x] for x in ("name","note","subset","n","mode","status")]==[
                name,str(note),subset,str(n),mode,truth]
            key = row["key"]
            if truth=="SAT":
                assert len(key)==n and set(key)<=set("01") and satisfies(f,key)
            else:
                assert not key
        totals[note,truth]+=1
        if subset:
            totals[subset]+=1
            if any(int(row[k]) for k in ("single_repairs","guarded_repairs","block_repairs")):
                totals[subset+" with repair"]+=1
    assert next(log,None) is None
    assert totals==Counter({(7,"SAT"):116,(7,"UNSAT"):4,(11,"SAT"):449,(11,"UNSAT"):51,
                            (12,"SAT"):89,(12,"UNSAT"):11,"41 stalls":41,
                            "130 misses":130,"130 misses with repair":15})
    print("Checked 34 stress records and 720 historical decisions in three modes.",flush=True)


def run(*args):
    subprocess.run([sys.executable,"-B",*args],cwd=HOME,check=True)


def replay():
    with TemporaryDirectory() as d:
        dest = Path(d)
        run("tests.py")
        run("history.py","--repo",ROOT,"--out",dest/"history.csv")
        run("bounds.py","--repo",ROOT,"--out",dest/"stress.csv")
        for file in ("history.csv","stress.csv"):
            assert (dest/file).read_bytes()==(DATA/file).read_bytes(),file
    print("The history and stress logs reproduced byte for byte.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions.")
    parser=argparse.ArgumentParser(description=__doc__)
    choice=parser.add_mutually_exclusive_group()
    choice.add_argument("--demo",action="store_true",help="Two examples in Python only")
    choice.add_argument("--replay",action="store_true",help="Also recompile and run the deterministic experiments")
    choice.add_argument("--all-logs",action="store_true",help="Also verify the ten-way benchmark (Linux)")
    args=parser.parse_args()
    if args.demo:
        demonstration()
    else:
        study()
        run("benchmark.py","--repo",ROOT,"--verify",DATA)
        if args.replay:
            replay()
        if args.all_logs:
            run("../compare_unified.py")
