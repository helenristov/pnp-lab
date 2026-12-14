"""Bounded clause proofs and a separate retrospective census of all keys."""
from census import ROOT,keys,cases
from study import exact_small_radius
from repair import bit
from probe import Probe
from collections import Counter
from random import Random
from itertools import product,combinations
from pathlib import Path
import json

DEPTH=8
TRIALS=(0,2,4,6,8)
EXTRA_SEED=78300641


def additional():
    rng=Random(EXTRA_SEED)
    pool=[(a*i,b*j,c*k) for a,b,c in combinations(range(1,65),3)
          for i,j,k in product((1,-1),repeat=3)]
    for i in range(1,101):
        yield f'additional-{i:03}',64,rng.sample(pool,256)


def examine(name,n,F):
    p=Probe(n,F)
    answers=p.all_targets(DEPTH)
    # Only now enumerate the keys. Retain targets with both sides represented.
    S=set(keys(n,F))
    if S:
        both=(1<<n)-1
        either=0
        for x in S:
            both &= x
            either |= x
        varies=both^either
    else:varies=0
    eligible=[a for a in answers if bit(a)&varies]
    # Choose the first target in signed numeric-ID trial order, with budget 8.
    first=next(iter(answers),None)
    initial=('unknown' if first is None else 'unsatisfiable' if not S else
             'two_sided' if first in eligible else 'forced')
    # Exhaustive key check of every certificate. For a forced direction
    # the opposite side must be empty. Any solver error fails the audit.
    for t in answers:
        q=bit(t)
        if not q&varies:
            assert not S or bool(next(iter(S))&q)==(t>0)
        else:
            assert all(bool(x&q)==(t>0) or x^q in S for x in S)
    # A literal with no opposing occurrence gets a zero-test proof.
    pure=[v for v in eligible if not any(-v in c for c in F)]
    hindsight=exact_small_radius(n,F,S)
    return dict(name=name,models=len(S),hindsight=hindsight,solutions_seen=p.complete_at_first,proofs=[[v,d] for v,d in answers.items()],
                live=eligible,pure=pure,first_target=first,first_kind=initial,
                trials=p.trials,complete_branches=p.obs['complete_branch'])


def summary(rows):
    return dict(cases=len(rows),solvable=sum(bool(r['models']) for r in rows),
                first_prior_to_key=sum(r['solutions_seen']==0 and r['models']>0 for r in rows),
                first_live_prior_to_key=sum(r['solutions_seen']==0 and r['first_kind']=='two_sided' for r in rows),
                hindsight= dict(Counter(str(r['hindsight'][0] if r['hindsight'] else 'none') for r in rows if r['models'])),
                first=dict(Counter(r['first_kind'] for r in rows)),
                with_pure=sum(bool(r['pure']) for r in rows),
                any_complete=sum(bool(r['complete_branches']) for r in rows),
                live_by_depth={str(d):sum(any(a in r['live'] and k<=d for a,k in r['proofs'])
                                           for r in rows) for d in TRIALS},
                tests=sum(r['trials'] for r in rows),
                live_with_no_complete=sum(bool(r['live']) and not r['complete_branches'] for r in rows))


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    result={}
    with (out/'proofs.jsonl').open('w') as f:
        for data in (cases(),additional()):
            group=[]
            for name,n,F in data:
                rec=examine(name,n,F)
                f.write(json.dumps(rec,sort_keys=True,separators=(',',':'))+'\n')
                f.flush()
                group.append(rec)
                if len(group)==100:
                    result[name.split('-')[0]]=summary(group)
                    print(name,summary(group),flush=True)
                    group=[]
    result['additional_seed']=EXTRA_SEED
    (out/'proofs.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'rerun')
    run(parser.parse_args().out)
