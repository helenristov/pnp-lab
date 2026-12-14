"""Run discovery before using the exact audit. No dependencies beyond Python."""
import json
import hashlib
from pathlib import Path
from collections import Counter
from census import keys, cases, dimacs, SEED, ROOT, valid
from repair import Planner, bit, apply, verify
from local import Compiled

LIMIT=4


def decide(n,F):
    planner=Planner(n,F)
    for r in range(1,LIMIT+1):
        cert=planner.find(r)
        if cert is not None:
            assert verify(n,F,cert)
            return cert
    return None


def exact_small_radius(n,F,S):
    """After discovery only. Find the least radius up to four among targets
    taking both values. For each candidate, all source keys must be covered.
    """
    if not S:return None
    both_one=(1<<n)-1
    any_one=0
    for x in S:
        any_one|=x
        both_one&=x
    viable=both_one^any_one
    p=Compiled(n,F)
    c=Counter(v for row in F for v in row)
    ts=sorted((s*i for i in range(1,n+1) if viable&bit(i) for s in (-1,1)),
              key=lambda x:(c[-x],abs(x),x))
    for r in range(1,LIMIT+1):
        for t in ts:
            mask=bit(t)
            for x in S:
                if bool(x&mask)==(t>0):continue
                if x^mask in S:continue
                if r==1:break
                y=p.move(x,t,r)
                if y is None:break
                assert y in S and bool(y&mask)==(t>0) and (x^y).bit_count()<=r
            else:
                return [r,t]
    return None


def inspect(name,n,F):
    cert=decide(n,F)
    # The audit receives the already frozen certificate or UNKNOWN.
    S=set(keys(n,F))
    if S:assert valid(min(S),F)
    distances=Counter()
    if cert:
        for x in S:
            y=apply(cert,F,x)
            assert y in S and bool(y&bit(cert['target']))==(cert['target']>0)
            dist=(x^y).bit_count()
            assert dist<=cert['radius']
            distances[dist]+=1
        if not S:kind='unsatisfiable'
        elif sum(distances.values())==distances[0]:kind='forced'
        else:kind='two_sided'
    else:kind='unknown'
    signature=hashlib.sha256(json.dumps(F,separators=(',',':')).encode()).hexdigest()
    oracle=exact_small_radius(n,F,S)
    return dict(name=name,sha256=signature,n=n,m=len(F),keys=len(S),certificate=cert,
                actual_changes=dict(sorted(distances.items())),kind=kind,
                hindsight_min=oracle)


def summarize(rows):
    n=len(rows)
    sat=sum(bool(v['keys']) for v in rows)
    g=Counter(x['kind'] for x in rows)
    hits=[r for r in rows if r['certificate']]
    first=Counter(x['certificate']['radius'] for x in hits)
    mixed=[r for r in rows if r['kind']=='two_sided']
    near=Counter(r['hindsight_min'][0] if r['hindsight_min'] else 'none'
                 for r in rows if r['keys'])
    return dict(inputs=n,sat=sat,unsat=n-sat,key_total=sum(r['keys'] for r in rows),
                certified=len(hits),first_budget={str(k):v for k,v in first.items()},
                kinds=dict(g),changed_keys=sum(sum(v for k,v in x['actual_changes'].items()
                                              if int(k)>0) for x in mixed),
                max_changed=max((int(k) for x in mixed for k in x['actual_changes']),default=0),
                two_sided_by_minimum={str(k):v for k,v in near.items()})


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    history=[]
    with (out/'audit.jsonl').open('w') as file:
        for name,n,F in cases():
            v=inspect(name,n,F)
            history.append(v)
            file.write(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
            file.flush()
            if len(history)%25==0:print(len(history),'inputs audited',flush=True)
    result={name:summarize([r for r in history if r['name'].startswith(name)])
            for name in ('prior','fresh')}
    result['examples']=[inspect(f,*dimacs(f)) for f in ['core.cnf','challenge.cnf','barrier.cnf']]
    result['fresh_seed']=SEED
    (out/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'rerun')
    print(json.dumps(run(parser.parse_args().out),indent=2))
