"""Independent controls for the analytic constructions and search results."""
from pathlib import Path
import argparse,csv,hashlib,io,json,math,tempfile
from functools import cache
from random import Random
from locks12 import (ROOT,valid,make,baseline,balanced,scramble,shuffle_matching,
                     dimacs,formulas,Checker)
from parity_proof import discover,equations,verify_proof,read_cnf
from batch import compare
from separator import proof as separate,certify
from extra import diagnostic

def hashes():
    for rel in ['baseline.sha256','plan.sha256']:
        for row in (ROOT/rel).read_text().splitlines():
            h,f=row.split(maxsplit=1)
            assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h,f

def minimax(n,f,given):
    """Slow independent minimization on tiny unsatisfiable restrictions.
    Exhaust every unset pivot. Optimize depth and leaf count separately.
    """
    @cache
    def rec(lits):
        chosen=set(lits)
        while True:
            unit=None
            for c in f:
                if chosen.intersection(c):continue
                rest=[x for x in c if -x not in chosen]
                if not rest:return 0,1
                if len(rest)==1:
                    unit=rest[0]
                    break
            if unit is None:break
            chosen.add(unit)
        costs=[]
        for v in range(1,n+1):
            if v in chosen or -v in chosen:continue
            a,b=rec(frozenset(chosen|{v})),rec(frozenset(chosen|{-v}))
            costs.append((1+max(a[0],b[0]),a[1]+b[1]))
        assert costs, 'unexpected satisfying branch'
        return min(x[0] for x in costs),min(x[1] for x in costs)
    result=rec(frozenset(given))
    rec.cache_clear()
    return result

def enum_controls(k,matching=None):
    n,f,_=make(k,matching)
    keys={word for word in range(1<<n) if valid(f,word)}
    assert len(keys)==2**(k+2)
    turns=set()
    for i in range(n):
        b=1<<i
        assert {bool(w&b) for w in keys}=={True,False}
        if all(w|b in keys for w in keys):turns.add(i+1)
        if all(w&~b in keys for w in keys):turns.add(-i-1)
    assert turns=={-1,1}
    for s in [-1,1]:
        opt,leaves=minimax(n,f,(-s,-2*s,-3*s))
        assert leaves>=2*k and 2**opt>=leaves
        if matching is None:
            assert (opt,leaves)==(1+(k-1).bit_length(),2*k)
    return opt,leaves

def write_csv(file,rows):
    out=io.StringIO()
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    file.write_bytes(out.getvalue().encode())

def generate(dest):
    rng=Random(327021)
    small=[]
    for k in range(1,5):
        for label,matching in [('chain',None),('mixed',shuffle_matching(k,rng))]:
            opt,leaves=enum_controls(k,matching)
            small.append(dict(blocks=k,graph=label,matching=str(matching or 'adjacent'),
                              keys=2**(k+2),min_depth=opt,min_leaves=leaves))
    write_csv(dest/'minimax.csv',small)
    print('Exhaustive and minimax controls passed.',flush=True)
    chains=[]
    for k in list(range(1,65))+[128,256,512,1024]:
        row=dict(k=k,n=3*k+2,m=8*k+2,lab_depth_formula=k,lab_nodes_formula=2**(k+1)-1,
                 lab_depth_run='',lab_nodes_run='',lab_cap_k_minus_1='',
                 balanced_depth=1+(k-1).bit_length(),balanced_nodes=4*k-1)
        for s in [-1,1]:
            if k<=16:
                d,count=baseline(k,s)
                assert (d,count)==(k,2**(k+1)-1)
                assert baseline(k,s,k-1)[0] is None
                row.update(lab_depth_run=d,lab_nodes_run=count,lab_cap_k_minus_1='unknown')
            assert balanced(k,s)==(row['balanced_depth'],row['balanced_nodes'])
        chains.append(row)
    write_csv(dest/'chains.csv',chains)
    print('Lab and balanced traces checked.',flush=True)
    topology=[]
    for k in list(range(1,17))+[24,32]:
        n,f,_=make(k)
        for variant in ['plain','scrambled']:
            if variant=='plain':g,t=f,1
            else:
                g,m=scramble(n,f,Random(3731+k))
                t=m[1]
            for sign in (-1,1):
                cap=1+(k-1).bit_length()
                pr,work=separate(n,g,t*sign,cap)
                assert pr and certify(n,g,t*sign,pr)==cap and len(pr[0][1])==4*k-1
                topology.append(dict(k=k,n=n,variant=variant,target=t*sign,
                                     depth=cap,nodes=len(pr[0][1]),**work))
    write_csv(dest/'separators.csv',topology)
    tests=[]
    for k in [1,2,3,4,8,16,32,64,128,256,512,1024]:
        for typ in ('chain','random'):
            for i in range(5):
                n,f,_=make(k,None if typ=='chain' else shuffle_matching(k,rng))
                g,mapping=scramble(n,f,rng)
                rows,found,conflict=discover(n,g)
                assert conflict is None and len(rows)==2*k and set(found)=={mapping[1],-mapping[1]}
                for t,proof in found.items():
                    assert len(proof)==1 and proof[0][1].bit_count()==2*k
                    assert verify_proof(n,g,rows,t,proof)
                tests.append(dict(graph=typ,k=k,n=n,trial=i+1,rows=len(rows),
                                  target=abs(mapping[1]),certified=len(found),
                                  sha256=hashlib.sha256(dimacs(n,g).encode()).hexdigest()))
                if k==16 and typ=='random' and i==0:
                    (dest/'shuffled50.cnf').write_bytes(dimacs(n,g).encode())
    write_csv(dest/'shuffled.csv',tests)
    n,f,_=make(16)
    (dest/'chain50.cnf').write_bytes(dimacs(n,f).encode())
    assert read_cnf(dest/'chain50.cnf')==(n,f)
    rows,got,conflict=discover(n,f)
    d,tr=balanced(16,save=True)
    (dest/'example.json').write_text(json.dumps(dict(assumptions=[-1,-2,-3],depth=d,
        trace=tr,rows=rows,proofs=got),indent=2)+'\n')
    # Omit one equation, an opposed clause proof, or part of the CNF encoding.
    j,w=got[1][0]
    for bad in [[],[(j,w^1)],[(j,0)]]:
        try:verify_proof(n,f,rows,1,bad)
        except AssertionError:pass
        else:raise AssertionError('corrupt parity proof accepted')
    assert not ({1,-1}&set(discover(n,f[1:])[1]))
    try:Checker(n,f).proof([-1,-2,-3],tr[:-1])
    except AssertionError:pass
    else:raise AssertionError('truncated tree accepted')
    groups=[len(equations(f)) for _,f in formulas('all')]
    assert len(groups)==500 and not any(groups)
    def h(p):return -p*math.log2(p)-(1-p)*math.log2(1-p)
    c=h(.25)-h(.02)-(1+h(.04))/2
    assert c>.048 and 2*257*2**(-256*c)<1 and 258/257*2**(-c)<1
    result=dict(tiny_cases=len(small),lab_sign_tests=32,balanced_sign_tests=2*len(chains),
        separator_proofs=len(topology),scrambled_cases=len(tests),scrambled_certificates=sum(r['certified'] for r in tests),
        largest_n=max(r['n'] for r in tests),prior_formulas=len(groups),prior_rows=sum(groups),
        entropy_constant=round(c,8),union_bound_256=round(2*257*2**(-256*c),8))
    (dest/'checks.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result,flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rerun',action='store_true',help='also regenerate the costly 105 full searches and fresh audit')
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--build',type=Path,help=argparse.SUPPRESS)
    args=ap.parse_args()
    hashes()
    if args.build:
        generate(args.build)
        return
    with tempfile.TemporaryDirectory() as folder:
        temp=Path(folder)
        generate(temp)
        saved=ROOT/'data'
        compare(saved)
        cases=list(csv.DictReader((saved/'comparison.csv').read_text().splitlines()))
        extra=list(csv.DictReader((saved/'extra.csv').read_text().splitlines()))
        for r,x in zip(cases,extra,strict=True):
            assert (r['name'],r['eligible'])==(x['name'],x['eligible'])
            for d in (10,11):
                expected=int(bool(r['old_best']) and int(r['old_best'])<=d)
                assert int(x[f'hit{d}'])==expected
        assert sum(int(x['nodes11']) for x in extra[5:])==2176036
        if args.rerun:
            compare(temp,True,args.workers)
            diagnostic(temp,args.workers)
        for new in temp.iterdir():
            assert (saved/new.name).read_bytes()==new.read_bytes(),new.name
        if args.rerun:assert {x.name for x in saved.iterdir()}=={x.name for x in temp.iterdir()}
    print('All checks passed.',flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    main()
