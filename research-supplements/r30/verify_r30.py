import sys, json, itertools, hashlib, collections, statistics, time, subprocess, platform
from pathlib import Path
root=Path(__file__).resolve().parent
repo=root/'repo'
sys.path.insert(0,str(repo))
sys.path.insert(0,str(repo/'experiments/safe-dial'))
import algebraic_lock as alg
import probe
from solvers.scc.unified_scc import UnifiedSCC
from solvers.scc.native_scc import NativeSCC
def parse(p):
    lines=[l.split() for l in p.read_text().splitlines() if l.strip() and not l.lstrip().startswith('c')]
    assert lines[0][:2]==['p','cnf']
    n,m=map(int,lines[0][2:])
    rows=[]; w=[]
    for i in map(int,itertools.chain.from_iterable(lines[1:])):
        if i: w.append(i)
        else: rows.append(tuple(w)); w=[]
    assert not w and len(rows)==m and all(len(c)==3 and len(set(map(abs,c)))==3 and all(1<=abs(l)<=n for l in c) for c in rows)
    return n, rows
def violations(rows,bits):
    return sum(not any(bits[abs(l)-1]==(l>0) for l in c) for c in rows)
receipt={x['file']:x for x in json.loads((root/'replay/crossbench_receipt.json').read_text())['instances']}
solvers={(c.__name__,b):c(backend=b) for c in [UnifiedSCC,NativeSCC] for b in ['python','cpp']}
raw={}; vals={}
for name,r in receipt.items():
    p=(root/'replay/r30_cnfs'/name) if name.startswith('q') else (repo/'experiments/safe-dial/instances'/name)
    n,rows=parse(p); scope=collections.Counter(tuple(sorted(map(abs,c))) for c in rows); d=[sum(c.count(i)-c.count(-i) for c in rows) for i in range(1,n+1)]
    metrics=dict(n=n,m=len(rows),max_per_scope=max(scope.values()),distinct_scopes=len(scope),zero_balance_vars=d.count(0),max_abs_d=max(map(abs,d)),tally_violations=violations(rows,tuple(x>0 for x in d)),H_width3=(n-2)**2)
    if n<=16:
        basis=alg.closure(n,rows,3); a=alg.solve(n,rows,degree=3)
        metrics.update(deg3_rank=len(basis),deg3_linear_pivots=sum(i in basis for i in range(1,n+1)),deg3_forced_singletons=sum(i in basis and basis[i]&~((1<<i)|1)==0 for i in range(1,n+1)),deg3_unsat=0 in basis,deg3_solve_status=a.status,deg3_solve_stage=a.stage)
    if name.startswith('q'):
        proc=subprocess.run([sys.executable,'-B',str(repo/'experiments/safe-dial/probe.py'),str(p),'--strict'],capture_output=True,text=True,check=True)
        metrics.update(probe_strict_rc=proc.returncode,probe_strict_out=proc.stdout.strip())
    assert all(r[k]==v for k,v in metrics.items()), (name,metrics,r)
    raw[name]={'receipt_match':True,'metrics':metrics,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    if not name.startswith('q'): continue
    assignments=list(itertools.product((0,1),repeat=n))
    counts=[violations(rows,b) for b in assignments]; vals[name]=counts
    models=[''.join(map(str,b)) for b,v in zip(assignments,counts) if not v]
    raw[name].update(model_count=len(models),min_violations=min(counts),violation_histogram=collections.Counter(counts),forced_bits={i+1:models[0][i] for i in range(n) if models and len({m[i] for m in models})==1},strict_empty_panel=probe.branch(n,rows,{},strict=True).status,solvers={})
    legacy_samples=[]
    for _ in range(301):
        t=time.perf_counter_ns(); probe.probe(n,rows); legacy_samples.append(time.perf_counter_ns()-t)
    raw[name]['legacy_probe_median_us']=statistics.median(legacy_samples)/1000
    for (kind,b),solver in solvers.items():
        ans=solver.solve(n,rows)
        dec=solver.decide_certified(n,rows)
        assert ans['status']==dec==('SAT' if models else 'UNSAT')
        if models: assert ans['key'] in models
        cov=ans['coverage']; pairs=cov['clauses']
        assert all((v==0)==(violations(pairs,a)==0) for a,v in zip(assignments,counts))
        assert all(any(set(c).issubset(row) for c in pairs) for row in map(set,rows))
        for pair,src in zip(pairs,cov['sources']):
            assert len(src)==2
            a,c=(set(rows[i-1]) for i in src)
            assert set(pair)==a&c and len(a-c)==len(c-a)==1 and next(iter(a-c))==-next(iter(c-a))
        if not models:
            cert=ans['two_sat']['certificate']
            for start,target,indices in [(cert['variable'],-cert['variable'],cert['to_negative']),(-cert['variable'],cert['variable'],cert['to_positive'])]:
                for index in indices:
                    a,c=pairs[index-1]
                    assert -start in (a,c)
                    start=c if a==-start else a
                assert start==target
        samples=[]
        for _ in range(301):
            t=time.perf_counter_ns(); solver.solve(n,rows); samples.append(time.perf_counter_ns()-t)
        raw[name]['solvers'][kind+'/'+b]={'median_us':statistics.median(samples)/1000,'decision_only':dec,'certificate_equivalence_exhaustive':True,'source_resolution_verified':True,'unsat_paths_verified':not models,'answer':ans}
    print(name, 'models',len(models),'strict empty',raw[name]['strict_empty_panel'],'mins',min(counts),[(k,v['median_us'],v['answer']['status'],v['answer']['coverage']['method'],len(v['answer']['coverage']['clauses']),v['answer'].get('key')) for k,v in raw[name]['solvers'].items()],flush=True)
    print('legacy median us',raw[name]['legacy_probe_median_us'],flush=True)
for q in [63,64]:
    f,g=vals[f'q{q}_F.cnf'],vals[f'q{q}_G.cnf']
    print('mod',q,all((a-b)%q==0 for a,b in zip(f,g)),collections.Counter(a-b for a,b in zip(f,g)))
    raw[f'pair_q{q}']={'modular_oracle_equal':all((a-b)%q==0 for a,b in zip(f,g)),'difference_histogram':collections.Counter(a-b for a,b in zip(f,g))}
for name in ['S.cnf','U.cnf']:
    n,r=parse(repo/'experiments/safe-dial/instances'/name)
    result=probe.panel(n,r,[1,2,5],strict=True)
    raw[name]['strict_panel']=[(b,a.status,alg.text_bits(a.key,n) if a.key is not None else None) for b,a in result]
    print(name,raw[name]['strict_panel'])
blocks=repo/'experiments/safe-dial/instances/blocks28.cnf'
raw['blocks28.cnf']['exact_run']=subprocess.check_output([sys.executable,'-B',str(repo/'experiments/safe-dial/exact.py'),str(blocks),'--tables-only','--trace'],text=True)
raw['metadata']={'commit':subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip(),'python':sys.version,'platform':platform.platform(),'archive_md5':hashlib.md5((root/'replay.zip').read_bytes()).hexdigest(),'timing':'301 warmed calls per solver/backend/input; median wall clock, parsed input, excludes build/load'}
(root/'LockLab-R30-Verification.json').write_text(json.dumps(raw,indent=2)+'\n')
