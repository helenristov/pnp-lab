"""Lower bound on the best ternary cover for each tested restricted formula."""
from data import *
from panels import jobs,generate
from screen import improve,transform
from solve import evaluate,pairs
from collections import Counter

def pack_disjoint(rows):
    # Row IDs in a fixed deterministic component. Check support disjointness directly.
    seen=set();ix=[]
    for j,t in enumerate(rows):
        s=set(map(abs,t))
        if s.isdisjoint(seen):ix.append(j);seen.update(s)
    assert len(seen)==3*len(ix)
    return [rows[i] for i in ix]

def run(dest):
    report=[];proofs={}
    logs=unpack(dest/'density.json.gz')
    for case in jobs('density'):
        g,n,k,s=case
        if k*8!=n*4//3:continue
        F,_=generate(case)
        limit=(96*len(F)).bit_length()-1
        for seal in (False,True):
            _,b=transform(n,F,2,seal)
            start=b['wild']
            for i in range(3):
                b['wild']=[(a+i)%3 for a in start]
                w,moves=improve(n,F,b)
                m,_=pairs(n,F,b,w)
                st,info=evaluate(n,F,m)
                assert logs[str(s)]['attempts'][int(seal)*3+i]['q']==info['q']
                if st is None:
                    witness=[];out='inconsistent'
                else:
                    witness=max([pack_disjoint(a) for a,_ in st[2]],key=len,default=[])
                    out='proved over cap' if len(witness)>limit else 'inconclusive'
                name=f'{s}-{int(seal)}-{i}'
                proofs[name]=witness
                report.append(dict(id=name,n=n,seed=s,seal=seal,rotation=i,cap=limit,q=info['q'],lower=len(witness),reason=out))
    writecsv(dest/'packing.csv',report);pack(dest/'packing.json.gz',proofs)
    print(Counter(r['reason'] for r in report))
    for n in [768,3072,6144]:
        w=[a['lower'] for a in report if a['n']==n and a['q']!=None]
        print(n,min(w),max(w))
if __name__=='__main__':run(Path(sys.argv[1]))
