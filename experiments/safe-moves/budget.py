"""Compare one global bounded search to repeated proofs of each variable's settings."""
from growth import series
from engine import *
from verify import Check
from cnf import satisfies
from random import Random


def extra():
    for n in (160,192,224,256):
        for i in range(12):
            seed=17000000+n*100+i
            rng=Random(seed)
            g=[tuple(v*rng.choice((1,-1)) for v in rng.sample(range(1,n+1),3))
               for _ in range((426*n+50)//100)]
            yield seed,n,g


def check_key(n,f,s):
    assert len(s)==n and set(s)<={'0','1'} and satisfies(f,[0]+list(map(int,s)))


def refutation(checker,base,sequence):
    """Incremental replay from a set of simultaneous assumptions."""
    it=iter(sequence)
    def node(initial,assume):
        lit=next(it)
        true=initial.copy()
        queue=list(assume)
        while queue:
            a=queue.pop()
            if -a in true:
                assert not lit
                return
            if a in true:continue
            true.add(a)
            for c in checker.watch[a]:
                if any(b in true for b in c):continue
                free=[b for b in c if -b not in true]
                if not free:
                    assert not lit
                    return
                if len(free)==1:queue.extend(free)
        assert lit>0 and lit not in true and -lit not in true
        node(true,[lit])
        node(true,[-lit])
    node(set(),base)
    assert next(it,None) is None


def check(n,f,log):
    checker=Check(f)
    assert log['root_nodes']<=2*n*n
    if log['root']==1:check_key(n,f,log['root_key'])
    if log['root']==-1:
        assert len(log['root_tree'])==log['root_nodes']
        refutation(checker,[],log['root_tree'])
    assigned=set()
    events=log['rounds']
    assert 1<=len(events)<=n+1
    for i,a in enumerate(events):
        assert a['nodes']<=2*n*n
        batch=set()
        for x,tree in a['proofs']:
            assert len(tree)<=n and 1<=abs(x)<=n and -x not in batch
            refutation(checker,list(assigned)+[x],tree)
            batch.add(-x)
        assert all(v not in assigned and -v not in assigned for v in batch)
        now=checker.close(list(assigned|batch))
        if a['result']==1:
            check_key(n,f,a['key'])
            assert all((a['key'][abs(v)-1]=='1')==(v>0) for v in assigned|batch)
        elif a['result']==-1:
            assert now is None
        else:
            assert now is not None and (bool(batch)==(i+1<len(events)))
            assigned=now
        if a['result']:assert i+1==len(events)
    assert log['root']*events[-1]['result']!=-1


def run(out,jobs):
    from tempfile import TemporaryDirectory
    from statistics import median
    entry=list(series())+list(extra())
    with TemporaryDirectory() as d:
        exe=Path(d)/'budget'
        subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-Wall','-Wextra',str(ROOT/'budget.cpp'),'-o',str(exe)],check=True)
        logs=generate(exe,[(n,f) for _,n,f in entry],0,jobs)
    write_records(out/'budget.jsonl.gz',logs)
    with (out/'backbones.csv').open() as src:
        backs={int(a['seed']):a for a in csv.DictReader(src)}
    rows=[]
    label={1:'SAT',-1:'UNSAT',0:'OPEN'}
    for (seed,n,f),log in zip(entry,logs,strict=True):
        check(n,f,log)
        rounds=log['rounds']
        status=label[rounds[-1]['result']]
        root=label[log['root']]
        if seed in backs:
            expected=backs[seed]['status']
            assert root in (expected,'OPEN') and status in (expected,'OPEN')
            if expected=='SAT':
                fixed=set(map(int,backs[seed]['fixed'].split()))
                assert all(-x in fixed for a in rounds for x,_ in a['proofs'])
        rows.append(dict(n=n,seed=seed,sha256=sha256(dimacs(n,f)).hexdigest(),direct=root,
                 direct_nodes=log['root_nodes'],probe=status,rounds=len(rounds),
                 first_proofs=len(rounds[0]['proofs']),probe_nodes=sum(q['nodes'] for q in rounds),
                 nodes_to_answer=sum(q['nodes'] for q in rounds[:-1])+(rounds[-1]['first'] or rounds[-1]['nodes'])))
    save(out/'budget.csv',rows)
    table=[]
    for n in sorted({a['n'] for a in rows}):
        z=[a for a in rows if a['n']==n]
        row=dict(n=n,count=len(z),direct=sum(a['direct']!='OPEN' for a in z),
                 probe=sum(a['probe']!='OPEN' for a in z),
                 both=sum(a['probe']!='OPEN' and a['direct']!='OPEN' for a in z),
                 neither=sum(a['probe']=='OPEN' and a['direct']=='OPEN' for a in z),
                 root_median=median(a['direct_nodes'] for a in z),
                 per_dial_median=median(a['nodes_to_answer'] for a in z))
        table.append(row)
        print(row,flush=True)
    save(out/'budget_summary.csv',table)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    p.add_argument('--jobs',type=int,default=3)
    a=p.parse_args()
    run(a.out,a.jobs)
