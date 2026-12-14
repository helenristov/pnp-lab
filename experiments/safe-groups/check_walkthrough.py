"""Check the interactive counts and moves against independent Python calculations."""
import json
from subprocess import check_output
from itertools import product
from pathlib import Path
from oracle import exact
from safe_groups import read_cnf, describe

if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Tests require assertions, remove -O.")
    base=Path(__file__).resolve().parent
    data=json.loads(check_output(['node',str(base/'check_walkthrough.js')],text=True))
    n,f=read_cnf(base/'instances'/'blocks28.cnf')
    assert data['formula']==list(map(list,f))
    assert len(data['settings'])==32 and len(data['traces'])==5
    for word,count,settled,pairs in data['settings']:
        b=dict(enumerate(map(int,word),5))
        assert exact(f+[(i if v else -i,) for i,v in b.items()],range(1,n+1))[0]==count
        assert sum(any(b.get(abs(x))==(x>0) for x in c) for c in f[4:22])==settled
        for a,t in product((0,1),repeat=2):
            vals={**b,1:a,10:t}
            assert sum(any(vals[abs(x)]==(x>0) for x in c) for c in f[4:22])==pairs[2*a+t]
        assert (settled==18)==(word=='01000')
    for cap,r in enumerate(data['traces'],1):
        d=describe(n,f,cap,False)
        assert r['nodes']==d['group_nodes'] and r['remaining']==d['clauses_remaining']
        assert [(tuple(a['group']),a['removed'],a['left']) for a in r['steps']]==[
            (a['literals'],a['removed'],a['remaining']) for a in d['steps']]
    print('Walkthrough passed all 32 settings, 128 neighbor pairs, five caps and six moves.')
