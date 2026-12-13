"""Research note replication. No external packages. Use Python 3.12."""
from pathlib import Path
from itertools import combinations, product
from collections import Counter
from random import Random
import csv
import json
from hashlib import sha256
from algebraic_lock import solve, SIX, text_bits, verify, columns
import orientation as original
from stress import pair, exact, tree, triples

OUT = Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)


def dataset(sizes,seed):
    rng=Random(seed)
    for n in sizes:
        pool=[tuple(a*b for a,b in zip(t,s)) for t in combinations(range(1,n+1),3)
              for s in product((-1,1),repeat=3)]
        for sample in range(1,101):
            yield n,sample,rng.sample(pool,4*n)


def evaluate(name,sizes,seed,again):
    rows=[]
    with (OUT/(name+'.csv')).open('w',newline='') as of:
        for n,i,f in dataset(sizes,seed):
            if again:
                models=original.models(n,f)
                count=len(models)
            else:
                count,_,_=exact(n,f)
            row=dict(n=n,id=i,sha256=sha256(repr(f).encode()).hexdigest(),solutions=count)
            if again:
                for k in (3,4):
                    ans=original.orient(n,f,k)
                    assert ans.status!='SAT' or ans.witness in models
                    assert ans.status!='UNSAT' or count==0
                    row['local'+str(k)]=ans.status
            for d in (3,4):
                ans=solve(n,f,d)
                if ans.status=='SAT':
                    assert count and original.satisfies(f,ans.key)
                    assert original.satisfies(original.flip(f,ans.mask),(1<<n)-1)
                if ans.status=='UNSAT':
                    assert not count
                col='degree'+str(d)
                row[col]=ans.stage
                row[col+'_key']='' if ans.key is None else text_bits(ans.key,n)
                row[col+'_linear_rank']=ans.linear_rank
            if not rows:
                writer=csv.DictWriter(of,fieldnames=list(row))
                writer.writeheader()
            rows.append(row)
            writer.writerow(row)
            if i==100:
                of.flush()
                print(name,n,'satisfiable',sum(bool(r['solutions']) for r in rows[-100:]),
                      *(Counter(r[c] for r in rows[-100:]) for c in ('degree3','degree4')),flush=True)
    for col in (('local3','local4') if again else ())+('degree3','degree4'):
        print(name,col,dict(Counter(r[col] for r in rows)))
    if again:
        assert [sum(r[col]=='UNKNOWN' for r in rows) for col in ('local3','local4')]==[373,140]
        assert sum(bool(r['solutions']) for r in rows)==463


def save_cnf(name,n,f):
    (OUT/(name+'.cnf')).write_text('p cnf %s %s\n'%(n,len(f))+
        ''.join(' '.join(map(str,c))+' 0\n' for c in f))


def examples():
    target=int('010110101101'[::-1],2)
    twin = SIX[:-1] + [tuple(l+6 if l>0 else l-6 for l in c) for c in SIX[:-1]]
    twin = original.flip(twin,(45 | (45<<6)) ^ target)
    records={}
    for name,n,f in [('A',6,SIX[:-1]),('B',6,SIX),('lab',12,original.flip(original.lock(12),4095^target)),
                     ('twin',12,twin),('ring',12,original.ring()),('ringB',12,original.ring(True))]:
        count=len(original.models(n,f))
        assert exact(n,f)[0]==count
        save_cnf(name,n,f)
        rec={'solutions':count}
        for d in (3,4):
            r=solve(n,f,d)
            assert r.status!='SAT' or original.satisfies(f,r.key)
            assert r.status!='UNSAT' or not count
            rec['degree'+str(d)]=vars(r)
        print(name,rec,flush=True)
        records[name]=rec
    # Validate all 2^6 possible polarity flips for both six-dial formulas.
    for mask in range(64):
        x=solve(6,original.flip(SIX[:-1],mask),4)
        assert x.key==45^mask and x.rank==56
        assert solve(6,original.flip(SIX,mask),4).status=='UNSAT'
    assert len(triples())==155
    assert len({p for t in triples() for p in combinations(t,2)})==465
    for name,f in zip(('S','U'),pair()):
        save_cnf(name,31,f)
        count,key,leaves=exact(31,f)
        assert count==(1 if name=='S' else 0)
        records[name]={'solutions':count,'exact_tree_leaves':leaves}
        for d in (3,4):
            ans=solve(31,f,d)
            assert ans.status=='UNKNOWN' and ans.linear_rank==0
            records[name]['degree'+str(d)]=vars(ans)
        trace=tree(31,f)
        assert all(s!='UNKNOWN' for p,s,k in trace)
        assert sum(1<<(31-len(p)) for p,_,_ in trace)==1<<31
        assert all(a==b or not a[0].startswith(b[0]) for a in trace for b in trace)
        assert [k for _,s,k in trace if s=='UNIQUE']==([text_bits(key,31)] if count else [])
        records[name]['split_tree']=trace
        print(name,records[name],flush=True)
    (OUT/'examples.json').write_text(json.dumps(records,indent=2)+'\n')


if __name__=='__main__':
    import sys
    tasks=sys.argv[1:] or ['examples','original','larger']
    for task in tasks:
        if task=='examples':examples()
        elif task=='original':evaluate(task,range(4,10),20261213,True)
        elif task=='larger':evaluate(task,(10,12,14,16),20261214,False)
        else:raise SystemExit('Choose examples, original, or larger')
