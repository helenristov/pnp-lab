"""Reproduce one limit of the LockLab Unified heuristic and test a remedy."""
import argparse
from collections import defaultdict, Counter
import csv
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys

from locklab import Solver, satisfies


def wire(a, b, pad, opposite=False):
    """The two binary clauses for a=b or a!=b, padded to width three."""
    return [(u*a, (u if opposite else -u)*b, v*pad)
            for u, v in product((1, -1), repeat=2)]


def make(k, connected=False):
    """Every triple of the first five must have a 1 and a 0."""
    f = [tuple(sign*x for x in row) for row in combinations(range(1, 6), 3)
         for sign in (1, -1)]
    for j in range(k):
        a = 6 + 4*j
        b, c, d = a+1, a+2, a+3
        f += wire(a,b,c) + wire(a,c,d) + wire(a,d,b)
        if connected:
            f.append((b, -c, 1 if not j else b-4))
    assert len(f) == len(set(f)) == 20 + (12 + int(connected))*k
    return 5 + 4*k, f


def rewrite(n, f):
    """Find signed links by resolution. No knowledge of the input generator."""
    binaries, padded = set(), set()
    for row in f:
        if len(row)==2:
            binaries.add(frozenset(row))
        if len(row)!=3:
            continue
        for lit in row:
            pair = frozenset(x for x in row if x != lit)
            if (pair,-lit) in padded:
                binaries.add(pair)
            padded.add((pair,lit))
    graph = defaultdict(list)
    for pair in binaries:
        if frozenset(-x for x in pair) in binaries:
            a,b = sorted(pair,key=abs)
            opposite = int((a<0)==(b<0))
            graph[abs(a)].append((abs(b),opposite))
            graph[abs(b)].append((abs(a),opposite))
    # A negative representative means the opposite of its positive dial.
    rep = {}
    for x in range(1,n+1):
        if x in rep:
            continue
        rep[x] = x
        stack = [x]
        while stack:
            y = stack.pop()
            for z,flip in graph[y]:
                want = -rep[y] if flip else rep[y]
                if z in rep:
                    if rep[z]!=want:
                        return [()], None
                else:
                    rep[z]=want
                    stack.append(z)
    out = []
    for row in f:
        row = tuple(dict.fromkeys(rep[abs(x)]*(1 if x>0 else -1) for x in row))
        if not any(-x in row for x in row):
            out.append(row)
    return out, rep


def expand(n, key, rep):
    return ''.join(str(int(key[abs(rep[i])-1]) ^ int(rep[i]<0)) for i in range(1,n+1))


def compare(s, n, f):
    reduced, rep = rewrite(n, f)
    a = s.solve(n, f)
    b = s.solve(n, reduced)
    assert a["status"] == b["status"]
    if b["status"] == "SAT":
        assert rep is not None and satisfies(f, expand(n,b["key"],rep))
    return a, b, reduced


def stress(s, upto):
    out=[]
    for connected in (False,True):
        for k in range(upto+1):
            n, f = make(k, connected)
            a, b, reduced = compare(s,n,f)
            assert a["status"] == "UNSAT" and reduced==make(0)[1]
            x,y = a["work"],b["work"]
            assert x["splits"] == (2**k-1 if k>=3 else 0) and y["splits"]==0
            assert x["nodes"]==2*x["splits"]+1
            out.append(dict(layout="linked" if connected else "separate",groups=k,n=n,m=len(f),
                status=a["status"],splits=x["splits"],nodes=x["nodes"],probes=x["probes"],
                proof_checks=x["proof_checks"],remaining_dials=len({abs(v) for c in reduced for v in c}),
                remaining_clauses=len(reduced),new_splits=y["splits"],new_nodes=y["nodes"],
                new_probes=y["probes"],new_proof_checks=y["proof_checks"]))
    return out


def test(s):
    rng = Random(50320261)
    tally=Counter()
    for i in range(600):
        n=rng.randrange(4,10)
        dials=range(1,n+1)
        f=[]
        for _ in range(rng.randrange(1,6)):
            f+=wire(*rng.sample(dials,3),opposite=bool(rng.getrandbits(1)))
        for _ in range(rng.randrange(1,4*n)):
            f.append(tuple(x*rng.choice((-1,1)) for x in rng.sample(dials,3)))
        rng.shuffle(f)
        a,b,reduced=compare(s,n,f)
        red,rep=rewrite(n,f)
        assert red==reduced
        expected=False
        for key in map(''.join,product("01",repeat=n)):
            good = satisfies(f,key)
            if good:
                assert rep and expand(n,key,rep)==key and satisfies(red,key)
                expected=True
            if satisfies(red,key):
                assert rep and satisfies(f,expand(n,key,rep))
        assert expected==(a["status"]=="SAT")
        tally[a["status"]]+=1
    print("Small cases checked against all assignments",dict(tally))


def published(s, repo):
    d=repo/"benchmarks"/"data"
    with (d/"labels.csv").open(newline="") as fh:
        truth={r["case"]:r["expected"] for r in csv.DictReader(fh)}
    with (d/"manifest.csv").open(newline="") as fh:
        hashes={r["case"]:r["cnf_sha256"] for r in csv.DictReader(fh)}
    total=Counter()
    with gzip.open(d/"inputs.jsonl.gz","rt") as fh:
        for tag,group,n,clauses in map(json.loads,fh):
            f=list(map(tuple,clauses))
            text=f"p cnf {n} {len(f)}\n"+''.join(' '.join(map(str,c))+' 0\n' for c in f)
            assert hashes[tag]==sha256(text.encode('ascii')).hexdigest()
            a,b,reduced=compare(s,n,f)
            assert truth.pop(tag)==a["status"]
            total.update({a["status"]:1, "rewritten":int(f!=reduced),
                          "baseline_splits":a["work"]["splits"],"new_splits":b["work"]["splits"]})
    assert not truth and len(hashes)==2160
    print("Published suite",dict(total))


if __name__=="__main__":
    if not __debug__:
        sys.exit("Assertions must be enabled.")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo",type=Path,help="Optional pnp-lab checkout for the published suite")
    cli.add_argument("--out",type=Path,default=Path("rerun.csv"))
    cli.add_argument("--groups",type=int,default=16,choices=range(17))
    args=cli.parse_args()
    solver=Solver()
    results=stress(solver,args.groups)
    with args.out.open("w",newline="") as fh:
        writer=csv.DictWriter(fh,fieldnames=list(results[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print("Constructed decisions verified",len(results))
    test(solver)
    if args.repo:
        published(solver,args.repo)
