"""Quick checks and optional clean regeneration of all control and sample data."""
import argparse
import json
import tempfile
from itertools import product,combinations
from random import Random
from pathlib import Path
from links import HERE,EXE,normalized,solve,sweep,verified
from audit import exact,audit
from design import bridge
from condition import split
import replay,study,trials,build_walkthrough

def brute(n,f):
    keys=[b for b in product((0,1),repeat=n) if all(
        any(b[abs(x)-1]==int(x>0) for x in c) for c in f)]
    fixed=set()
    pairs=set()
    if keys:
        for i in range(1,n+1):
            if all(k[i-1]==keys[0][i-1] for k in keys):
                fixed.add(i if keys[0][i-1] else -i)
        for a,b in combinations(range(1,n+1),2):
            if a in fixed or -a in fixed or b in fixed or -b in fixed:continue
            if len({k[a-1]^k[b-1] for k in keys})==1:
                pairs.add((a,b if keys[0][a-1]==keys[0][b-1] else -b))
    return len(keys),fixed,pairs

def tiny(n,f,use_fast):
    truth=brute(n,f)
    assert truth==exact(n,f)
    ref=solve(n,f,fast=False,proof=True)
    audit(n,f,ref,truth)
    if all(len(c)==3 for c in f):
        assert sweep(normalized(f),'all',False)[0]==sweep(normalized(f),'near',False)[0]
    stronger=split(n,f,depth=1,prior=ref,fast=False)
    audit(n,f,stronger,truth)
    if use_fast:
        assert solve(n,f,fast=True,proof=True)==ref

def promise_check():
    # Check (s = t) OR F on all 256 subsets of the eight signed clauses.
    # A five-literal disjunction is split into three clauses with private helpers.
    def split5(row):
        a,b,c,d,e=row
        return any((a or b or u) and (not u or c or v) and (not v or d or e)
                   for u,v in product([0,1],repeat=2))
    for w in product([0,1],repeat=5):assert split5(w)==any(w)
    for mask in range(256):
        good=set()
        for a,b in product([0,1],repeat=2):
            for x in range(8):
                if all(split5((1-a,b,*[(x^c)>>i&1 for i in range(3)]))
                       and split5((a,1-b,*[(x^c)>>i&1 for i in range(3)]))
                       for c in range(8) if (mask>>c)&1):
                    good.add((a,b))
        assert good==({(0,0),(1,1)} if mask==255 else set(product([0,1],repeat=2)))

def quick():
    rng=Random(110572)
    all3=list(product(*[(-i,i) for i in range(1,4)]))
    for mask in range(256):
        tiny(3,[c for i,c in enumerate(all3) if (mask>>i)&1],EXE.is_file() and mask%8==0)
    for n in range(1,8):
        for j in range(60):
            f=[]
            for _ in range(rng.randint(1,5*n)):
                width=min(3,n) if j%2 else rng.randint(1,min(3,n))
                f.append(tuple(x*rng.choice([-1,1]) for x in rng.sample(range(1,n+1),width)))
            tiny(n,f,EXE.is_file() and j%6==0)
    tiny(0,[],False)
    tiny(0,[()],False)
    counts={}
    rule=bridge(1,2,3,4,5,6,7)
    for a,b in product((0,1),repeat=2):
        counts[a,b]=brute(7,rule+[(1 if a else -1,),(2 if b else -2,)])[0]
    assert [k for k,v in counts.items() if not v]==[(1,0)]
    promise_check()
    print('Verified 678 tiny formulas, distance filtering, case splits, bridge and reduction.',flush=True)
    replay.run()
    assert build_walkthrough.render()==(HERE/'Follow-the-Link.html').read_text(encoding='utf8')
    print("Rebuilt both dial paths and all ten clause witnesses.",flush=True)

def full():
    if not EXE.is_file():
        print('The Python-only full run may take much longer. See README for optional C++ build.',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        study.run(work)
        trials.run(work)
        expected=HERE/'results'
        assert {p.name for p in work.iterdir()}=={p.name for p in expected.iterdir() if p.suffix in ('.json','.csv')}
        for file in work.iterdir():
            assert file.read_text(encoding='utf8')==(expected/file.name).read_text(encoding='utf8'),file.name
        print('All saved results match a clean regeneration.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    quick()
    if args.full:full()
