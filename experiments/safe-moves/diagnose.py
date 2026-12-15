"""Post hoc unrestricted reference search. Not a preprocessing stage."""
from engine import *
from growth import series
from verify import Check,satisfies


def verify(n,f,log):
    keys=log['keys']
    for s in keys:
        assert len(s)==n and set(s)<={'0','1'} and satisfies(f,[0]+list(map(int,s)))
    frozen={(i+1 if z[0]=='1' else -(i+1)) for i,z in enumerate(zip(*keys)) if len(set(z))==1}
    # Each variable outside frozen actually occurs both ways in the witness set.
    checker=Check(f)
    it=iter(log['tree'])
    def branch(ctx):
        x=next(it)
        if x>0:
            assert x<=n and x not in ctx and -x not in ctx
            branch(ctx+[x])
            branch(ctx+[-x])
        else:
            a=checker.close(ctx)
            if x==0:assert a is None
            else:assert x==-1 and keys and a is not None and frozen<=a
    branch([])
    assert next(it,None) is None
    return frozen


def run(out):
    from tempfile import TemporaryDirectory
    items=list(series())
    with TemporaryDirectory() as d:
        exe=Path(d)/'diagnostic'
        subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-Wall','-Wextra',str(ROOT/'diagnostic.cpp'),'-o',str(exe)],check=True)
        result=subprocess.run([str(exe)],input=b''.join(dimacs(n,f) for s,n,f in items),stdout=subprocess.PIPE,check=True)
    logs=list(map(json.loads,result.stdout.splitlines()))
    write_records(out/'diagnostic.jsonl.gz',logs)
    rows=[]
    with (out/'growth.csv').open() as src:
        for (seed,n,f),log,a in zip(items,logs,csv.DictReader(src),strict=True):
            assert a['seed']==str(seed) and a['sha256']==sha256(dimacs(n,f)).hexdigest()
            fixed=verify(n,f,log)
            sat=bool(log['keys'])
            assert ('SAT' if sat else 'UNSAT')==a['unified']
            rows.append(dict(seed=seed,n=n,status=a['unified'],started=int(a['steps'])>0,answer=a['answer'],
               count=len(fixed) if sat else '',fraction=len(fixed)/n if sat else '',
               fixed=' '.join(map(str,sorted(fixed,key=abs))),keys=len(log['keys']),nodes=log['nodes'],proof_nodes=len(log['tree'])))
    save(out/'backbones.csv',rows)
    from statistics import median
    s=[a for a in rows if a['status']=='SAT' and not a['started'] and a['n']>=80]
    print('Large SAT without a first step',len(s),'positive backbone',sum(x['count']>0 for x in s),
          'median share',median(x['fraction'] for x in s),'at least half',sum(x['fraction']>=.5 for x in s))


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    run(p.parse_args().out)
