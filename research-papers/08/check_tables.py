"""Check Section 9 against the recorded results in both study directories."""
from pathlib import Path
from collections import Counter
import csv,hashlib
def records(name):
    folder=Path(__file__).resolve().parent/name
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split(None,1)
        if hashlib.sha256((folder/path).read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
    with (folder/'results.csv').open(newline='') as f:
        return list(csv.DictReader(f))
if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")
A=records('study-1')
B=records('study-2')
assert (len(A),len(B))==(124,488)
P=[r for r in A if r['family']=='connected']
assert len(P)==42
assert len(set((r['k'],r['status']) for r in P))==12
assert len(set((r['k'],r['status']) for r in B))==62
T=Counter()
for r in P:
    k=int(r['k']);neg=r['status']=='UNSAT'; m=r['policy'];s=r['solver']
    assert int(r['variables'])==40*k+7 and int(r['clauses'])==10660*k+20+int(neg)
    if m=='standard':
        assert (int(r['nodes']),int(r['single_repairs']),int(r['proof_checks']))==(1,38*k+2,5+int(neg))
    elif m=='off':
        assert k==1 and neg and int(r['nodes'])=={'UnifiedSCC':2335,'NativeSCC':785}[s]
    elif m=='pure-only':
        assert k==1 and (int(r['nodes']),int(r['single_repairs']),int(r['proof_checks']))==(2+int(neg),39,0)
    else: raise ValueError(m)
    if k==1 and neg:T[s,m]+=1
assert len(T)==6
seen=set()
for r in B:
    k=int(r['k']); neg=r['status']=='UNSAT'; m=r['policy'];s=r['solver']
    assert int(r['variables'])==8*k+6 and int(r['clauses'])==56*k+20+int(neg)
    if m in ('off','pure-only'): target=4*2**k+3 if neg else 3
    elif m=='first-only':target=3 if neg else 2
    elif m in ('standard','inspected'):
        target=1
        assert (int(r['single_repairs']),int(r['proof_checks']))==(2,6+int(neg))
    else:raise ValueError(m)
    assert int(r['nodes'])==target
    seen.add((s,m,k,neg))
for s in ['UnifiedSCC','NativeSCC']:
    for m in ['standard','pure-only','off','first-only']:
        for k in range(1,16):
            for neg in [True,False]:assert (s,m,k,neg) in seen
print('Study I:',len(A),'calls including',len(P),'on the connected family.')
print('Study II:',len(B),'calls. Both tables and the companion SAT counts match.')
