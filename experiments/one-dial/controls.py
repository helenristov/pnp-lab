"""Run the sparse-first policy from scratch. Reject damaged evidence."""
from copy import deepcopy
from locks import ROOT,read,size,formulas
from example import first
from verify import Checker
import csv

def controls(folder=ROOT/'data'):
    byname={r['name']:r for r in csv.DictReader((folder/'cases.csv').read_text().splitlines())}
    total=0
    for name,f in formulas('all'):
        row=byname[name]
        t,hits,trees=first(size(name),f)
        assert (str(t) if t else '')==row['global9_few_first']
        if t is not None:
            assert hits==int(row['global9_few_before'])
        total+=1
    assert total==len(byname)==500
    name,f=next(formulas('original'))
    proof=read(folder/'original-evidence.jsonl')[0]
    assert proof['name']==name and proof['repairs'][0][0]==-5
    for test in range(3):
        damaged=deepcopy(proof)
        if test==0:damaged['repairs'][0][1].pop()
        if test==1:damaged['repairs'][0][1][0][1]=[0]
        if test==2:damaged['units']=[p for p in proof['units'] if p[0]!=-22]
        try:Checker(64,f).row(damaged)
        except AssertionError:pass
        else:raise AssertionError('Undetected damage')
    print('All 500 first answers and their encounter counts agree. Rejected three damaged records.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions.')
    controls()
