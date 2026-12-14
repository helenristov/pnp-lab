"""Finite audit of the two control groups. No SAT oracle needed."""
from itertools import product
from gate import build, dimacs
from census import keys, valid, ROOT
from repair import bit
from collections import Counter


def audit(out):
    clauses=list(product((1,-1),(2,-2),(3,-3)))
    counts=Counter()
    sizes=Counter()
    for code in range(256):
        H=[c for j,c in enumerate(clauses) if code>>j&1]
        # Ground truth is direct evaluation over eight words.
        good=[s for s in range(8) if valid(s,H)]
        gate=build(3,H)
        F,n,D,L=gate.F,gate.n,gate.D,gate.L
        S=set(keys(n,F))
        assert 0 in S and valid(0,F)
        assert n==5*D
        assert all((x&gate.G) in (0,gate.G) and (x&gate.Z) in (0,gate.Z) for x in S)
        union=0
        for x in S:
            union|=x
            y=gate.fallback(x)
            assert y in S and not y&1 and (x^y).bit_count()<=L+1
            if good:
                y=gate.short(x,good[0])
                assert y in S and y&1 and (x^y).bit_count()<=D
        assert union==(1<<n)-1  # zero key plus a 1 in each position
        active=[x for x in S if x&1 and not x&2]
        assert {gate.extract(x) for x in active}==set(good)
        # Every possible close answer for h=1 on the zero key yields a witness.
        assert {gate.extract(x) for x in S if x&1 and x.bit_count()<=D}==set(good)
        # Find a source excluding each competing signed target by direct
        # Hamming-distance checks on the enumerated models. Group bits that
        # always agree, to avoid repeated tests for copies.
        pinned=sorted(x for x in S if x&2)
        assert len(pinned)==2
        for i in range(2,D+3):
            for value in (False,True):
                b=bit(i)
                x=next(k for k in pinned if bool(k&b)!=value) if i!=2 else (0 if value else pinned[0])
                dist=min((x^y).bit_count() for y in S if bool(y&b)==value)
                assert dist>D
                if not good:assert dist>=L+1
        # h=0 is also excluded by a pinned source. h=1 is excluded in NO cases.
        assert min((pinned[0]^y).bit_count() for y in S if not y&1)>=L+1
        if not good:
            assert all(x&gate.G and x.bit_count()>=L+1 for x in S if x&1)
        counts['inputs']+=1
        counts['yes' if good else 'no']+=1
        counts['keys']+=len(S)
        sizes[n]+=1
        if code in (127,255):
            name='yes' if good else 'no'
            (out/f'hidden-{name}.cnf').write_text(dimacs(3,H))
            (out/f'gate-{name}.cnf').write_text(dimacs(n,F))
    return dict(counts=dict(counts),sizes=dict(sorted(sizes.items())))


if __name__=='__main__':
    import json,argparse
    from pathlib import Path
    if not __debug__:raise SystemExit('Enable assertions.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=ROOT/'rerun')
    out=cli.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    record=audit(out)
    text=json.dumps(record,indent=2,sort_keys=True)+'\n'
    (out/'gate.json').write_text(text)
    print(text)
