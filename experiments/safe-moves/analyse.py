"""Paired archive results. Each level is run afresh on each formula."""
from collections import Counter
from pathlib import Path
import argparse
from engine import archive,read_records,save
from verify import finish


def run(out,stages=(0,1,2,3,4),scalar=False):
    totals=[]
    suite=list(archive())
    for stage in stages:
        rows=[]
        for (name,fam,n,f,lab,old),rec in zip(suite,read_records(out/f'proofs{stage}.jsonl.gz'),strict=True):
            a=finish(n,f,rec,True,scalar and stage==4)
            assert a['answer'] in ('OPEN',lab) and a['rewrite'] in ('OPEN',lab)
            assert (not a['folds'] or stage>=1) and (not a['depth1'] or stage>=2) and (not a['depth2'] or stage>=4)
            rows.append(dict(case=name,family=fam,expected=lab,previous=old,**a))
        save(out/f'cases{stage}.csv',rows)
        for name,s in [('all',rows),('blocked',[a for a in rows if a['previous']=='proved above cap'])]+[
             (fam,[a for a in rows if a['family']==fam]) for fam in ('SATLIB','Mixed','Parity')]:
            c=Counter(a['rewrite'] for a in s)
            d=Counter(a['answer'] for a in s)
            totals.append(dict(stage=stage,subset=name,inputs=len(s),moved=sum(a['steps']>0 for a in s),
                direct_sat=c['SAT'],direct_unsat=c['UNSAT'],direct=c['SAT']+c['UNSAT'],
                table_added=c['OPEN']-d['OPEN'],sat=d['SAT'],unsat=d['UNSAT'],decided=d['SAT']+d['UNSAT'],
                open=d['OPEN'],propagations=sum(a['propagations'] for a in s)))
        print(totals[-5],totals[-4],flush=True)
    save(out/'summary.csv',totals)


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    p.add_argument('--scalar',action='store_true')
    a=p.parse_args()
    run(a.out,scalar=a.scalar)
