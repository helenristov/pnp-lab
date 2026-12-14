"""Audit the saved results with a small separate DPLL routine. Python 3.10+."""
import argparse
from collections import Counter
from pathlib import Path
from itertools import chain
import hashlib
import json

def possible(clauses):
    """Complete recursive search with single-literal propagation, no P2."""
    while clauses:
        c=min(clauses,key=len)
        if not c:return False
        if len(c)>1:
            v=Counter(abs(i) for c in clauses for i in c).most_common(1)[0][0]
            return possible([(v,)]+clauses) or possible([(-v,)]+clauses)
        t=c[0]
        clauses=[tuple(l for l in c if l!=-t) if -t in c else c for c in clauses if t not in c]
    return True

def accepts(key,rows):
    return all(any((key[abs(x)-1]=='1')==(x>0) for x in c) for c in rows)

def read(p):
    return list(map(json.loads,p.read_text().splitlines()))

def check(data,reference):
    assert len(data)==len(reference)
    sat=unsat=0
    for c,r in zip(data,reference,strict=True):
        assert r['case']=='{}-{}-{}'.format(c['group'],c['n'],c['id'])
        rows=[tuple(s) for s in (c['rows'] if 'rows' in c else c['clauses'])]
        if r['status']=='SAT':
            assert len(r['key'])==c['n'] and set(r['key'])<={'0','1'}
            assert accepts(r['key'],rows)
            sat+=1
        else:
            assert r['status']=='UNSAT' and not possible(rows)
            unsat+=1
    return sat,unsat

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,help='Include the original 120 cases.')
    ap.add_argument('--results',type=Path,default=Path(__file__).resolve().parent/'final')
    a=ap.parse_args()
    d=a.results
    if not __debug__:ap.error('Run with assertions.')
    print('New cases, SAT and UNSAT',check(read(d/'new-inputs.jsonl'),read(d/'new.jsonl')),flush=True)
    if a.repo:
        path=a.repo/'experiments'/'proof-gaps'/'inputs'/'stalls.jsonl'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads((d/'inputs.json').read_text())['inputs/stalls.jsonl']
        old=read(path)
        print('Previous cases, SAT and UNSAT',check(old,read(d/'captured.jsonl')),flush=True)
        base={f"{r['group']}-{r['n']}-{r['id']}":r for r in old}
        for label in ['certificates','triggered']:
            found=0
            for r in read(d/(label+'.jsonl')):
                if r.get('status')=='SAT':
                    assert accepts(r['key'],base[r['case']]['clauses'])
                    found+=1
            print(label,'complete keys checked',found)
    for r in json.loads((d/'structured.json').read_text()):
        rows=[[int(x) for x in line.split()[:-1]] for line in (d/(r['case']+'.cnf')).read_text().splitlines()[1:]]
        assert accepts(r['direct']['key'],rows)
        if r['status']=='SAT':assert accepts(r['key'],rows)
    print('Checked the structured examples.')

if __name__=='__main__':main()
