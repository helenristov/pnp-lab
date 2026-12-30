"""Verify each formula's truth and the complete timed log with the Python standard library."""
from collections import Counter,defaultdict
from itertools import product
import argparse,csv,gzip,json,random,sys
from pathlib import Path
from tempfile import TemporaryDirectory
import summarize
from summarize import aggregate, open_runs
from cases import DATA,HERE,inputs,csv_rows,digest,canonical

def model(n,formula,key):
    assert len(key)==n and set(key)<={'0','1'}
    literals={i if b=='1' else -i for i,b in enumerate(key,1)}
    return all(not literals.isdisjoint(row) for row in formula)

def contradiction(f):
    # Derive each equation by testing all 8 local assignments, then XOR
    # the equations together. Every variable cancels and the right side must be 1.
    grouped=defaultdict(list)
    for c in f:grouped[tuple(sorted(map(abs,c)))].append(c)
    odd=False
    cnt=Counter()
    for variables,rows in grouped.items():
        allowed=[]
        for bits in product((False,True),repeat=3):
            values=dict(zip(variables,bits))
            if all(any(values[abs(v)]==(v>0) for v in c) for c in rows):allowed.append(sum(bits)%2)
        assert len(allowed)==4 and len(set(allowed))==1
        odd^=bool(allowed[0])
        cnt.update(variables)
    return odd and all(c%2==0 for c in cnt.values())

def rup(n,f,proof):
    # A learned clause follows if asserting its negation yields a unit conflict.
    # This implementation never asks a solver for a judgement.
    occ=defaultdict(list)
    units=[]
    def remember(row):
        assert len(row)==len(set(map(abs,row))) and all(1<=abs(x)<=n for x in row)
        if len(row)==1:units.append(row[0])
        for x in row:occ[-x].append(row)
    def refutes(row):
        true=set()
        stack=units+[-x for x in row]
        while stack:
            lit=stack.pop()
            if -lit in true:return True
            if lit in true:continue
            true.add(lit)
            for c in occ[lit]:
                last=None
                for v in c:
                    if v in true:break
                    if -v not in true:
                        if last is not None:break
                        last=v
                else:
                    if last is None:return True
                    stack.append(last)
        return False
    assert proof and proof[-1]==[]
    for row in f:remember(row)
    for i,row in enumerate(proof):
        if not refutes(row):raise ValueError(f'Invalid RUP step {i+1} {row}')
        if row:remember(row)
        else:assert i==len(proof)-1
    return len(proof)

def ground_truth(folder):
    truth={}
    cnt=Counter()
    total=0
    with gzip.open(folder/'certificates.jsonl.gz','rt') as src:
        for spec,man,(name,kind,proof),lab in zip(inputs(),csv_rows(DATA/'manifest.csv'),map(json.loads,src),csv_rows(folder/'labels.csv'),strict=True):
            tag,family,n,f=spec
            assert tag==name==lab['case']==man['case'] and family==lab['family']==man['family'] and tag not in truth
            assert int(man['m'])==len(f) and int(man['n'])==n and man['cnf_sha256']==digest(canonical(n,f))
            assert all(len(c)==len(set(map(abs,c)))==3 and all(1<=abs(x)<=n for x in c) for c in f)
            if kind=='key':
                assert model(n,f,proof)
                status='SAT'
            elif kind=='RUP':
                total+=rup(n,f,proof)
                status='UNSAT'
            elif kind=='odd parity':
                assert contradiction(f)
                status='UNSAT'
            else:raise ValueError(kind)
            assert lab['expected']==status and lab['certificate']==kind
            if family=='SATLIB':assert status==('SAT' if tag.startswith('uf') else 'UNSAT')
            truth[tag]=family,n,f,status
            cnt[kind]+=1
    assert len(truth)==2160
    print(f'Checked {len(truth)} truth certificates, {dict(cnt)}. {total} valid RUP steps.',flush=True)
    return truth

def allowed_paths(solver, status):
    if status == 'TIMEOUT':
        return {'cutoff'}
    if solver == 'unified':
        return {'search', 'xor'}
    if solver in ('xor-direct', 'xor-repairs'):
        return {'fallback', 'xor'}
    return {'lab'} if solver in ('direct', 'repairs') else {'external'}

def runs(folder,truth):
    env=json.loads((folder/'environment.json').read_text())
    assert not env['smoke']
    assert type(env['repeats']) is int and env['repeats'] > 0, 'positive integer repeats required'
    assert isinstance(env['versions'], dict) and set(env['versions']) == set(summarize.NAMES), 'wrong method set'
    assert truth, 'no cases'
    for p,h in env['code_sha256'].items():assert digest((HERE/p).read_bytes())==h
    cap=env['timeout_s']*1e9
    names=list(env['versions'])
    seq=random.Random(env['order_seed'])
    labels=list(truth)
    counts=Counter()
    with open_runs(folder) as stream:
        log=csv.DictReader(stream)
        for r in range(1,env['repeats']+1):
            order=labels.copy();seq.shuffle(order)
            for tag in order:
                family,n,f,status=truth[tag]
                solvers=names.copy();seq.shuffle(solvers)
                for solver in solvers:
                    row=next(log)
                    assert row['case']==tag and row['solver']==solver and int(row['round'])==r
                    assert row['family']==family and row['expected']==status and int(row['n'])==n
                    actual=row['status']
                    assert actual in (status,'UNKNOWN','TIMEOUT')
                    assert row['path'] in allowed_paths(solver, actual), (solver, actual, row['path'])
                    if actual=='SAT':assert model(n,f,row['key'])
                    else:assert not row['key']
                    if actual=='TIMEOUT':assert row['ns']=='' or int(row['ns'])>cap
                    else:assert 0<int(row['ns'])<=cap
                    counts[actual]+=1
        assert next(log,None) is None
    print(f'Checked {sum(counts.values())} solver calls and all returned keys. {dict(counts)}',flush=True)
if __name__=='__main__':
    if not __debug__:sys.exit('Run Python with assertions enabled.')
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--certs',type=Path,default=DATA)
    arg.add_argument('--truth-only',action='store_true')
    arg.add_argument('--results',type=Path,default=HERE/'results')
    opt=arg.parse_args()
    truth=ground_truth(opt.certs)
    if not opt.truth_only:
        runs(opt.results,truth)
        if opt.results.resolve() == (HERE / 'results').resolve():
            # Rebuild in a temporary folder. Never replace the published evidence during a check.
            with TemporaryDirectory() as tmp:
                aggregate(opt.results, destination=Path(tmp), quiet=True)
                for filename in ('summary.csv', 'paired.csv', 'by_case.csv', 'Lock-Lab-Scorecard.html'):
                    assert (Path(tmp) / filename).read_bytes() == (opt.results / filename).read_bytes(), filename
            print('The summary, pairwise comparisons, per-case results and scorecard all match.')
