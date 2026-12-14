"""Reproduce the depth-nine comparison. Run from the extracted study directory."""
from itertools import combinations,product,chain
from multiprocessing import Pool
import argparse,random,hashlib,json,csv,io
from pathlib import Path
from collections import Counter
from retry import cases,scan,certify,Checker,Probe,literals
from locks12 import ROOT
from locks import digest,read
from certify import evidence
from parity_proof import equations

def fresh():
    rand=random.Random(12142026)
    triples=[(a*i,b*j,c*k) for i,j,k in combinations(range(1,81),3)
             for a,b,c in product((1,-1),repeat=3)]
    for i in range(1,101):
        yield 'test-%03d'%i,80,rand.sample(triples,320)

def discover_case(row):
    name,n,f=row
    p=Probe(n,f,'global')
    old=p.scan(9)
    actual,stats=scan(n,f,2,9)
    assert set(dict(old['proofs']))<=set(actual)
    return dict(name=name,digest=digest(f),old=old,work=stats,found=[
        [t,d,proof] for t,(d,proof) in actual.items()])

def audit_case(row):
    name,n,f=row
    return evidence(name,f,n)

def evaluate(row,r,e):
    name,n,f=row
    assert e['name']==r['name']==name and digest(f)==e['digest']==r['digest']
    facts,fixed=Checker(n,f).row(e)
    sat='impossible' not in e
    eligible=set(facts)
    found={}
    for t,d,proof in r['found']:
        assert t not in found and 0<=d<=9 and certify(n,f,t,proof)==d
        found[t]=d
    old=dict(r['old']['proofs'])
    assert set(old)<=set(found)
    if sat:
        assert set(found)<=eligible|fixed
        assert {t:d for t,d in old.items() if t in eligible}=={
            t:d for t,(_,_,d) in facts.items() if d<=9}
    convert=lambda b:int(bool(b))
    hit=[t for t in literals(n) if t in found and t in eligible]
    # The depth of a particular valid certificate is an upper bound.
    return dict(name=name,sha256=digest(f),sat=int(sat),eligible=convert(eligible),
                old_hit=convert(set(old)&eligible),retry_hit=convert(hit),
                old_best=min([d for _,_,d in facts.values()],default=''),
                retry_best=min([found[t] for t in hit],default=''),
                verified_targets=' '.join(map(str,hit)),
                old_nodes=r['old']['nodes'],retry_nodes=r['work']['nodes'],
                old_scores=r['old']['scores'],retry_scores=r['work']['scored'],
                old_satisfying_paths=sum(r['old']['hit_counts']),retry_satisfying_paths=r['work']['hits'],
                retries=r['work']['retries'],xor_rows=len(equations(f)))

def encode(obj):return json.dumps(obj,separators=(',',':'),sort_keys=True)+'\n'
def generate(path,func,rows,workers):
    with Pool(workers) as pool,path.open('w',newline='') as out:
        for j,item in enumerate(pool.imap(func,rows),1):
            out.write(encode(item));out.flush()
            if j==5 or j%10==0:print(path.name,j,flush=True)

def compare(dest,full=False,workers=4):
    rows=list(chain(cases(),fresh()))
    assert len(rows)==105
    if full:
        generate(dest/'runs.jsonl',discover_case,rows,workers)
        generate(dest/'test-evidence.jsonl',audit_case,rows[5:],workers)
    audits=read(ROOT/'baseline/inputs/five-evidence.jsonl')+read(dest/'test-evidence.jsonl')
    data=[evaluate(*x) for x in zip(rows,read(dest/'runs.jsonl'),audits,strict=True)]
    cols=['sat','eligible','old_hit','retry_hit','old_nodes','retry_nodes','old_scores',
          'retry_scores','old_satisfying_paths','retry_satisfying_paths','retries','xor_rows']
    out=io.StringIO()
    writer=csv.DictWriter(out,list(data[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(data)
    totals={}
    for group,a in [('diagnostic',data[:5]),('fresh',data[5:])]:
        totals[group]={'count':len(a),**{k:sum(r[k] for r in a) for k in cols}}
        totals[group]['misses']=[r['name'] for r in a if r['eligible'] and not r['retry_hit']]
        totals[group]['old_misses']=[r['name'] for r in a if r['eligible'] and not r['old_hit']]
    for name,contents in [('comparison.csv',out.getvalue()),('comparison.json',json.dumps(totals,indent=2)+'\n')]:
        if full:(dest/name).write_bytes(contents.encode())
        else:assert (dest/name).read_bytes()==contents.encode(),name
    print(json.dumps(totals,indent=2))
    return totals

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rerun',type=Path,help='Regenerate the scans and the audit in this directory')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    folder=args.rerun or ROOT/'data'
    folder.mkdir(parents=True,exist_ok=True)
    compare(folder,bool(args.rerun),args.workers)
