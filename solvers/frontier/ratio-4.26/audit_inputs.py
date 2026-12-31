"""Black-box QA of the existing pipeline and backdoor_tree on unseen inputs.
Usage: python3 -B audit_inputs.py /path/to/pnp-lab [input.cnf ...]
Files are checked as supplied. Default input is an independent 40-case set.
The test uses the original search, one fixed budget, and an independent checker.
"""
import csv,sys,hashlib,json
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError('Enable Python assertions')
repo=Path(sys.argv[1]).resolve()
front=repo/'solvers/frontier'
sys.path[:0]=[str(front),str(front/'tests'),str(repo/'solvers/engine/solver')]
from families import random_3sat
from check import check
from pipeline import solve
from backdoor import backdoor_tree, deletion_backdoor
from test_frontier import brute
from locklab import read
def cases():
    if sys.argv[2:]:
        for name in sys.argv[2:]:
            n,rows=read(name)
            if n<0 or any(len(r)>3 or any(not 1<=abs(v)<=n for v in r) for r in rows):
                raise ValueError('Expected a valid DIMACS formula of clause width at most three')
            yield Path(name).name,n,rows
    else:
        for n in (30,40,50,60):
            for i,d in enumerate((3.5,4.,4.26,4.5,5.)):
                for s in range(2):
                    seed=9510000+100*n+10*i+s
                    _,rows=random_3sat(n,d,seed)
                    yield str(seed),n,rows
def main():
    filename='user_audit.csv' if sys.argv[2:] else 'holdout.csv'
    out=[]
    records=[]
    for name,n,rows in cases():
        base=solve(n,rows)
        ans=backdoor_tree(n,rows,max_leaves=64,max_seconds=30)
        verdicts=set()
        for a in (base,ans):
            if a['status']!='UNKNOWN':
                check(n,rows,a);verdicts.add(a['status'])
        truth=brute(n,rows) if n<=12 else ''
        if truth:verdicts.add(truth)
        assert len(verdicts)<=1,(name,verdicts)
        info=ans['stats']
        row=dict(case=name,n=n,m=len(rows),input_sha256=hashlib.sha256(json.dumps([n,rows],separators=(',',':')).encode()).hexdigest(),
                 frontier=base['status'],tree=ans['status'],tree_checked=int(ans['status']!='UNKNOWN'),
                 leaves=info['leaves'],nodes=info['nodes'],depth=info['depth'],capped=int(ans.get('capped',False)),truth_if_small=truth)
        for label,kind in (("two_cnf","2-CNF"),("horn","Horn"),("dual_horn","dual Horn")):
            size=deletion_backdoor(n,rows,kind)
            row[label+"_lower"]=size["lower"]
            row[label+"_upper"]=size["upper"]
        out.append(row)
        records.append(dict(case=name,n=n,rows=rows,input_sha256=row['input_sha256'],frontier=base,tree=ans))
        print(name,base['status'],ans['status'],info['nodes'],flush=True)
    print(Counter((r['frontier'],r['tree']) for r in out))
    with open(Path(filename).with_suffix('.jsonl'),'w') as f:
        for rec in records:print(json.dumps(rec,separators=(',',':')),file=f)
    with open(filename,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader();w.writerows(out)
if __name__=='__main__':main()
