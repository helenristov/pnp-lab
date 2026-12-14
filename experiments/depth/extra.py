"""Post hoc cost comparison. Keep the planned depth-nine tests separate."""
from multiprocessing import Pool
from pathlib import Path
import json,csv,io
from batch import cases,fresh,Probe,Checker,read,ROOT,chain,digest

def run(row):
    name,n,f=row
    return [name]+[Probe(n,f,'global').scan(d) for d in (10,11)]

def diagnostic(dest,workers=4):
    inputs=list(chain(cases(),fresh()))
    evidence=read(ROOT/'baseline/inputs/five-evidence.jsonl')+read(dest/'test-evidence.jsonl')
    rows=[]
    with Pool(workers) as pool:
        for row,e,(name,*runs) in zip(inputs,evidence,pool.imap(run,inputs),strict=True):
            _,n,f=row
            assert name==row[0]==e['name'] and digest(f)==e['digest']
            facts,fixed=Checker(n,f).row(e)
            stats=dict(name=name,eligible=int(bool(facts)))
            for d,r in zip((10,11),runs):
                got=dict(r['proofs'])
                if 'impossible' not in e:
                    assert set(got)<=set(facts)|fixed
                    assert {t:v for t,v in got.items() if t in facts}=={
                        t:v for t,(_,_,v) in facts.items() if v<=d}
                stats.update({f'hit{d}':int(bool(set(facts)&set(got))),
                              f'nodes{d}':r['nodes'],f'scored{d}':r['scores']})
            rows.append(stats)
    o=io.StringIO()
    w=csv.DictWriter(o,rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    (dest/'extra.csv').write_bytes(o.getvalue().encode())
    for values in (rows[:5],rows[5:]):
        print('Extra comparison',len(values),{k:sum(r[k] for r in values) for k in rows[0] if k!='name'},flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    diagnostic(ROOT/'data',6)
