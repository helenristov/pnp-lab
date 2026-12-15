"""Extract one public-seed test case and verify its exact residual by enumeration."""
from engine import *
from itertools import product
from cnf import satisfies
from growth import series
from diagnose import verify
from verify import finish
from safety import audit as audit_safety


def run(out,ex):
    ix=249
    seed,n,f=list(series())[ix]
    assert seed==17012809
    proof=list(read_records(out/'diagnostic.jsonl.gz'))[ix]
    local=list(read_records(out/'growth.jsonl.gz'))[ix]
    assert local['steps']==[] and finish(n,f,local)['answer']=='OPEN'
    fixed=verify(n,f,proof)
    rest=[x for x in range(1,n+1) if x not in fixed and -x not in fixed]
    assert rest==[31,39,49,63,66,76,98]
    untouched=[(i+1,[v for v in c if -v not in fixed]) for i,c in enumerate(f) if not set(c)&fixed]
    assert len(untouched)==4
    rows=[]
    for x in product([0,1],repeat=len(rest)):
        bits={abs(l):int(l>0) for l in fixed}|dict(zip(rest,x))
        sat=satisfies(f,bits)
        assert sat==satisfies([c for j,c in untouched],bits)
        rows.append(dict(settings=''.join(map(str,x)),opens=int(sat),full_key=''.join(str(bits[i]) for i in range(1,129)) if sat else ''))
    assert sum(a['opens'] for a in rows)==50
    save(out/'settings.csv',rows)
    audit_safety(out)
    ex.mkdir(exist_ok=True)
    (ex/'lock128.cnf').write_bytes(dimacs(n,f))
    (ex/'lock128.json').write_text(json.dumps(proof,indent=1)+'\n')
    (ex/'local128.json').write_text(json.dumps(local,indent=1)+'\n')
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        exe=Path(d)/'check'
        subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17',str(ROOT/'spotcheck.cpp'),'-o',str(exe)],check=True)
        result=subprocess.check_output([str(exe)],input=dimacs(n,f)).decode()
    a,b,c=map(int,result.split())
    print('Independent first moves, legal moves, nodes',a,b,c,flush=True)
    assert (a,b)==(32768,0)
    (out/'spot.json').write_text(json.dumps(dict(seed=seed,possible_moves=a,legal=b,nodes=c,residual=untouched),indent=2)+'\n')
    for label in ('SAT','UNSAT'):
        for info,r in zip(archive(),read_records(out/'proofs4.jsonl.gz')):
            name,fam,n,g,expected,prior=info
            if prior=='proved above cap' and r['status']==label and any(z[2] for z in r['steps']):
                assert finish(n,g,r)['answer']==label
                (ex/(label.lower()+'.cnf')).write_bytes(dimacs(n,g))
                (ex/(label.lower()+'.json')).write_text(json.dumps(r,indent=1)+'\n')
                break


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    run(ROOT/'data',ROOT/'examples')
