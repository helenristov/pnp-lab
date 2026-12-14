"""A fixed radius dichotomy. See the supplement for the proof."""
from itertools import product
from repair import check_input,bit
from census import keys,valid,ROOT
from pathlib import Path
import json


def build_fixed(p,H,r=1):
    check_input(p,H)
    if r<1 or any(len(c)!=3 for c in H):raise ValueError('need positive r and strict triples')
    # u is free to change. All other coordinates are in groups of r+1.
    u,s,t=1,2,3
    rows=[(s,t,-u),(-s,-t,u)]
    def lifted(x):
        return x+3 if x>0 else x-3
    for j,(a,b,c) in enumerate(H):
        w=p+4+2*j
        v=w+1
        rows.extend([(s,t,w),(-s,-t,w),(-w,lifted(a),v),(-v,lifted(b),lifted(c))])
    size=p+3+2*len(H)
    next_id=size
    for x in range(2,size+1):
        for _ in range(r):
            next_id+=1
            for filler in (u,-u):
                rows.extend([(-x,next_id,filler),(x,-next_id,filler)])
    check_input(next_id,rows)
    return next_id,rows


def test_fixed():
    C=list(product((1,-1),(2,-2),(3,-3)))
    total=eligible=0
    for j in range(256):
        H=[c for i,c in enumerate(C) if j>>i&1]
        sat=any(valid(x,H) for x in range(8))
        n,F=build_fixed(3,H)
        S=set(keys(n,F))
        assert S
        both=(1<<n)-1
        either=0
        for x in S:
            either|=x
            both&=x
        assert both==0 and either==(1<<n)-1
        # Directly test every possible signed target at radius one.
        winning=[]
        for q in range(n):
            mask=1<<q
            for v in (0,1):
                if all(bool(x&mask)==v or x^mask in S for x in S):
                    winning.append((q+1)*(2*v-1))
        assert winning==([] if sat else [-1,1])
        total+=len(S)
        eligible+=int(bool(winning))
    return dict(hidden_inputs=256,locks_with_radius_one=eligible,keys=total)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=ROOT/'rerun')
    out=cli.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    text=json.dumps(test_fixed(),sort_keys=True,indent=2)+'\n'
    (out/'fixed.json').write_text(text)
    print(text)
