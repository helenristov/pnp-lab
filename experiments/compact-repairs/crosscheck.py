"""Independent checks. Enumerate by literal lists, compare Hamming neighbors
directly, and test bounded proofs against truth tables on small formulas.
"""
from pathlib import Path
from random import Random
from itertools import chain, combinations, product
from collections import Counter
import json
from census import ROOT, cases, keys, valid, dimacs
from probes_run import additional
from repair import Planner, apply, bit, verify
from local import Compiled
from probe import Probe


def enumerate_again(n,F):
    # Maintain signed occurrences. A newly falsified literal is the only
    # way to create a new unit. Branch in static occurrence order.
    watch={i:[] for i in range(-n,n+1)}
    freq=Counter()
    for clause in F:
        if not clause:return
        for v in clause:
            freq[abs(v)]+=1
            watch[-v].append(tuple(u for u in clause if v!=u))
    order=sorted(range(1,n+1), key=lambda j:(-freq[j],j))
    def rec(known,val,todo):
        while todo:
            literal=todo.pop()
            if literal in known:continue
            if -literal in known:return
            known.add(literal)
            if literal>0:val|=1<<(literal-1)
            for rest in watch[literal]:
                if not rest:return
                if -rest[0] in known:
                    if len(rest)==1:return
                    todo.append(rest[1])
                elif len(rest)==2 and -rest[1] in known:
                    todo.append(rest[0])
        for i in order:
            if i in known or -i in known:continue
            yield from rec(known.copy(),val,[i])
            yield from rec(known,val,[-i])
            return
        yield val
    yield from rec(set(),0,[c[0] for c in F if len(c)==1])


def covers(S,n,t,r):
    # Brute force all possible difference masks. No branching on clauses.
    q=bit(t)
    movable=[1<<j for j in range(n) if 1<<j!=q]
    extras=[sum(c) for d in range(1,r) for c in combinations(movable,d)]
    for x in S:
        if bool(q&x)==(t>0):continue
        y=x^q
        if y not in S and not any(y^extra in S for extra in extras):
            return False
    return True


def audit_counts(log):
    observations=Counter()
    records=[json.loads(line) for line in log.read_text().splitlines()]
    for idx,((name,n,F),row) in enumerate(zip(chain(cases(),additional()),records,strict=True),1):
        assert name==row['name']
        S=set(enumerate_again(n,F))
        assert len(S)==row['models']
        observations['inputs']+=1
        observations['models']+=len(S)
        if not S:
            assert row['hindsight'] is None
            continue
        observations['solvable']+=1
        assert row['hindsight']
        d,t=row['hindsight']
        assert any((x&bit(t))!=0 for x in S) and any(not x&bit(t) for x in S)
        assert covers(S,n,t,d)
        for u in row['live']:
            assert covers(S,n,u,1)
        if d>1:
            # Find one source counterexample for every cheaper direction.
            for j in range(1,n+1):
                q=bit(j)
                if not any(x&q for x in S) or not any(not x&q for x in S):continue
                for literal in (j,-j):
                    assert not covers(S,n,literal,d-1)
        observations['radius_'+str(d)]+=1
        if idx%25==0:print(idx,flush=True)
    return dict(observations)


def small():
    rng=Random(31052)
    stats=Counter()
    for n in range(3,9):
        pool=[tuple(v*s for v,s in zip(triple,sign))
              for triple in combinations(range(1,n+1),3)
              for sign in product((1,-1),repeat=3)]
        for _ in range(30):
            F=rng.sample(pool,rng.randrange(1,min(len(pool),4*n)+1))
            S={x for x in range(1<<n) if valid(x,F)}
            assert S==set(keys(n,F))==set(enumerate_again(n,F))
            stats['formulas']+=1
            p=Planner(n,F)
            machine=Compiled(n,F)
            all_proofs=Probe(n,F).all_targets(4)
            for d in (0,1,2):
                assert Probe(n,F).all_targets(d)=={u:v for u,v in all_proofs.items() if v<=d}
            for t in (q for j in range(1,n+1) for q in (-j,j)):
                if t in all_proofs:assert covers(S,n,t,1)
                dest=[y for y in S if bool(y&bit(t))==(t>0)]
                near={x:min(((x^y).bit_count() for y in dest),default=n+1) for x in S}
                for r in range(1,min(n,4)+1):
                    cert=p.target(t,r)
                    if cert:
                        assert verify(n,F,cert)
                        stats['certificates']+=1
                    for x in S:
                        ans=machine.move(x,t,r)
                        stats['point_tests']+=1
                        assert (ans is not None)==(near[x]<=r)
                        if ans is not None:assert ans in dest and (x^ans).bit_count()<=r
                        if cert:
                            z=apply(cert,F,x)
                            assert z in dest and (x^z).bit_count()<=r
    for filename,want in [('core.cnf',2),('challenge.cnf',4),('barrier.cnf',4)]:
        n,F=dimacs(filename)
        S=set(enumerate_again(n,F))
        assert S==set(keys(n,F))
        targets=[s*i for i in range(1,n+1) for s in (1,-1)]
        assert all(not covers(S,n,t,want-1) for t in targets)
        assert any(covers(S,n,t,want) for t in targets)
    n,F=dimacs('core.cnf')
    cert=Planner(n,F).find(2)
    cert['tree']['if_broken'].pop()
    assert not verify(n,F,cert)
    stats['damaged_rejected']+=1
    return dict(stats)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=ROOT/'rerun')
    cli.add_argument('--records',type=Path,default=ROOT/'data/proofs.jsonl')
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    result={'small':small(),'independent':audit_counts(args.records)}
    text=json.dumps(result,indent=2,sort_keys=True)+'\n'
    print(text)
    (args.out/'crosscheck.json').write_text(text)
