"""Quick independent checks, with optional full regeneration in a temporary folder."""
import argparse
import csv
from itertools import product,combinations
from random import Random
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from design import HERE,blocks,wrap,triangles,equal_ring
from safe_groups import verify,find_group,variables,read_cnf,deferrable
from boundary import two_sat, reduce_all, lift,make_table
from oracle import exhaustive_counts,exact,validate_trace
from solve import solve
import study
import trials


def local_checks(n,f):
    good = [dict(enumerate(bits,1)) for bits in product((0,1),repeat=n)
            if study.full_word(n,f,bits)]
    solutions,_=exact(f,range(1,n+1))
    assert solutions==len(good)
    if all(len(c)<=2 for c in f):
        value=two_sat(range(1,n+1),f)
        assert (value is not None)==bool(good)
        if good:
            assert value in good
    for row in exhaustive_counts(n,f,min(n,3)):
        g,nodes=find_group(f,row['size'])
        # The first successful size may be smaller than the current one.
        if g is not None:
            assert row['autarkies']>0 and len(g)==row['size']
            assert all(any(x in g for x in c) or all(-x not in g for x in c) for c in f)
            break
        assert row['autarkies']==0
        assert nodes<=2*n*((1<<row['size'])-1)
    eligible=[]
    for v in variables(f):
        touched=[c for c in f if v in c or -v in c]
        other=sorted(variables(touched)-{v})
        if all(any(verify(touched,dict(zip(other,values))|{v:b}) for b in (0,1))
               for values in product((0,1),repeat=len(other))):
            eligible.append(v)
    assert deferrable(f)==min(eligible,default=None)
    for cap in (1,3):
        tables,reduction=reduce_all(n,f,cap)
        post=f
        for t in tables:
            assert set(t.choices)==set(product((0,1),repeat=len(t.outside)))
            for a,b in t.choices.items():
                assert verify(t.removed,dict(zip(t.outside,a))|dict(zip(t.inside,b)))
            post=[c for c in post if set(t.inside).isdisjoint(map(abs,c))]
        validate_trace(post,reduction,cap)
        left=sorted(variables(reduction.rest))
        possible=False
        for word in product((0,1),repeat=len(left)):
            key=dict(zip(left,word))
            if verify(reduction.rest,key):
                possible=True
                assert lift(tables,reduction.extend(key)) in good
        assert possible==bool(good)
        result=solve(n,f,cap)
        if result['status']=='SAT':
            assert study.full_word(n,f,list(map(int,result['key'])))
        if cap>=n and good:
            assert result['status']=='SAT'


def quick():
    for mask in range(256):
        f=[tuple(a if i&(1<<(a-1)) else -a for a in (1,2,3)) for i in range(8) if mask&(1<<i)]
        local_checks(3,f)
    rng=Random(413511)
    for n in range(1,7):
        for _ in range(100):
            f=[]
            for _ in range(rng.randrange(1,18)):
                vs=rng.sample(range(1,n+1),rng.randint(1,min(n,3)))
                f.append(tuple(v if rng.getrandbits(1) else -v for v in vs))
            local_checks(n,f)
    local_checks(0,[])
    local_checks(0,[()])
    assert make_table([1],[(1,2),(-1,2)]) is None
    assert make_table([1],[(1,2),(-1,-2)]) is not None
    assert read_cnf(HERE/'instances/blocks28.cnf')==blocks(4)
    assert solve(*blocks(4))['key']=='1100010000010000010000010000'
    ring = read_cnf(HERE/'instances/equal6.cnf')
    assert ring == equal_ring(6)
    assert solve(*ring,cap=5)['status'] == 'UNKNOWN'
    assert solve(*ring,cap=6)['key'] in ('000000','111111')
    assert solve(*equal_ring(7),cap=6)['status'] == 'UNKNOWN'
    for n in (2,3,4):
        study.every_support(n)
    for n in range(2,5):
        g,h=triangles(n,[])
        matches={}
        for bits in product((0,1),repeat=g):
            if study.full_word(g,h,bits):
                assert bits[:n] not in matches
                matches[bits[:n]]=bits
        assert len(matches)==1<<n
    for linked in (True,False):
        n,f=wrap(3,[],3,linked)
        assert sum(study.full_word(n,f,w) for w in product((0,1),repeat=n))==8
    print("Verified 858 small formulas, K3 to K5 supports, key extensions and the 28-dial trace.")


def compare():
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        study.run(work)
        trials.run(work)
        reference=HERE/'results'
        expected={p.name for p in reference.iterdir() if p.suffix in ('.json','.csv')}
        assert expected=={p.name for p in work.iterdir()}
        for name in sorted(expected):
            assert (reference/name).read_text()==(work/name).read_text(), name
        print('All',len(expected),'saved result files reproduced.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Remove -O and enable assertions.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--full',action='store_true')
    args=cli.parse_args()
    quick()
    if args.full:
        compare()
