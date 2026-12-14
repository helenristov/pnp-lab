"""Make replayable proofs of the semantic audit. These are created after
the blind runs. Proofs deeper than nine are for diagnosis only."""
from multiprocessing import Pool
from pathlib import Path
import argparse
from locks import ROOT,formulas,size,literals,digest,write,key,threats
from search import Probe
from audit import Judge

def evidence(name,f,n):
    judge=Judge(n,f)
    refute=Probe(n,f,'global')
    item={'name':name,'digest':digest(f)}
    if judge.ask() is None:
        proof=refute.prove((),n,True)
        assert proof
        return {**item,'impossible':proof}
    units=[]
    fixed=set()
    for t in literals(n):
        if judge.ask(-t) is None:
            proof=refute.prove((-t,),n,True)
            assert proof
            units.append([t,proof])
            fixed.add(abs(t))
    verified=[]
    for t in literals(n):
        if abs(t) in fixed:continue
        for _,(a,b) in threats(f,t):
            if judge.ask(-a,-b) is not None:break
        else:
            # The order and pivot do not depend on the depth cap.
            # The checker recomputes the actual depth of each tree.
            trees=refute.check(t,n,True)
            assert trees is not None
            verified.append([t,trees])
    return {**item,'words':[key(x,n) for x in judge.cache],
            'units':units,'repairs':verified}

def one(row):
    return evidence(*row,size(row[0]))

def run(group,dest,workers):
    dest.mkdir(parents=True,exist_ok=True)
    with Pool(workers) as pool,(dest/(group+'-evidence.jsonl')).open('w') as out:
        for k,rec in enumerate(pool.imap(one,formulas(group)),1):
            write(out,rec)
            if k%25==0:print('Evidence',group,k,flush=True)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--group',choices=['original','holdout','larger'],default='original')
    ap.add_argument('--out',type=Path,default=ROOT/'rerun')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    run(args.group,args.out,args.workers)
