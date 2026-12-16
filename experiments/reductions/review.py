"""Audit archived reports and record the first point where a starting key was lost."""
from storage import ROOT,writecsv,unpack
from method import read
import csv,sys
from pathlib import Path
from collections import Counter
from check import check_product,check_wide,valid,brute
from families import digest,weave
from stress import change
from algebra import solve
def run(dest):
    rows=[]
    for r in csv.DictReader((dest/'lifts.csv').open()):
        name=r['id']
        n,F=read(dest/'bridge'/(name+'.nae'))
        a=unpack(dest/'bridge'/(name+'.result.json.gz'))
        assert digest(n,F)==r['quotient_sha256']
        if a['status']=='SAT':
            x=list(map(int,a['group_key']))
            assert valid(F,x)
            if 'trace' in a:check_product(n,F,a['trace'],x)
        if name.startswith('weave'):
            k=check_wide(n,F,a['trace'])
            rows.append(dict(id=name,minimum=k,**a['info']))
        if n<=27:
            truth=brute(n,F)
            assert (truth>0)==(a['status']=='SAT')
            if a['count'] is not None:assert truth==a['count']
            if name.startswith('old-'):
                ids={('old-'+d['form']+'-'+d['source']):d for d in csv.DictReader((ROOT/'prior/residual.csv').open())}
                assert truth==int(ids[name]['independent_count'])
    writecsv(dest/'guarantees.csv',rows)
    cases=[]
    for w in csv.DictReader((dest/'rescue.csv').open()):
        if w['phase']!='fresh' or w['final']!='OPEN':continue
        n=int(w['n']);seed=int(w['seed'])
        f,s=change(n,weave(n//96,seed+16),seed,int(w['edits']))
        assert digest(n,f)==w['sha256']
        rep,x,t=solve(n,f)
        test=t['parts'][-1]['test']
        assert x is None and w['after_descent']=='' and not test['hits']
        reason='nullity cap' if rep['reason']=='local cap' else 'inconsistent' if not test['consistent'] else 'no Boolean point'
        cases.append(dict(n=n,seed=seed,swaps=w['edits'],reason=reason,part_size=len(t['parts'][-1]['vertices']),**test))
    writecsv(dest/'misses.csv',cases)
    print('Unformed centers',Counter(a['reason'] for a in cases),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))

