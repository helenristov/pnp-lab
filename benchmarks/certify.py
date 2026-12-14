"""Produce one ground-truth certificate per input outside the timed region."""
import json,gzip,sys
from collections import Counter
from pathlib import Path
from pysat.solvers import Solver
from cases import inputs,DATA,holds,save_csv
def certify(out):
    labels=[]
    out.mkdir(exist_ok=True,parents=True)
    with gzip.open(out/'certificates.jsonl.gz','wt',encoding='ascii') as file:
        for name,group,n,f in inputs():
            if group=='Parity' and name.endswith('-1'):
                result,kind,proof='UNSAT','odd parity',None
            else:
                with Solver(name='glucose42',bootstrap_with=f,with_proof=True) as oracle:
                    if oracle.solve():
                        model=set(oracle.get_model())
                        result,kind,proof='SAT','key',''.join('1' if j in model else '0' for j in range(1,n+1))
                        assert holds(f,proof,n)
                    else:
                        # The verifier retains redundant clauses. Deletion lines can be skipped for RUP.
                        lines=[x for x in oracle.get_proof() if x and not x.startswith('d')]
                        assert lines[-1].strip()=='0' and all(s.split()[-1]=='0' for s in lines)
                        result,kind,proof='UNSAT','RUP',[list(map(int,x.split()[:-1])) for x in lines]
            if group=='SATLIB':assert result==('SAT' if name.startswith('uf') else 'UNSAT')
            if group=='Parity':assert result==('SAT' if name.endswith('-0') else 'UNSAT')
            labels.append(dict(case=name,family=group,expected=result,certificate=kind))
            file.write(json.dumps((name,kind,proof),separators=(',',':'))+'\n')
    save_csv(out/'labels.csv',labels)
    print(Counter((x['family'],x['expected']) for x in labels))
if __name__=='__main__':certify(Path(sys.argv[1]) if len(sys.argv)>1 else DATA)
