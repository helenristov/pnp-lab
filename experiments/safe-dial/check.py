"""Run these tests from the folder containing this file, with assertions enabled."""
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from random import Random
import json, csv, sys
from exact import solve_exact,plan
from probe import probe,panel,read_cnf,text_bits,verify,branch
from family import family,local_certificates


def count_models(n,f):
    """Independent exhaustive count by unit propagation and binary splitting."""
    def rec(clauses,available):
        while clauses:
            shortest=min(clauses,key=len)
            if not shortest:
                return 0
            if len(shortest)>1:
                occ=Counter(abs(v) for c in clauses for v in c)
                i=occ.most_common(1)[0][0]
                return rec([(i,)]+clauses,available)+rec([(-i,)]+clauses,available)
            x=shortest[0]
            available-=1
            clauses=[tuple(j for j in c if j!=-x) if -x in c else c
                     for c in clauses if x not in c]
        return 1<<available
    return rec(f,n)


def write(name,o):
    Path('results/'+name+'.json').write_text(json.dumps(o,indent=2)+'\n')
    print('Verified',name,flush=True)


def test_known():
    results={}
    for name in ('A','B','lab','twin','ring','ringB','S','U'):
        n,f=read_cnf('instances/'+name+'.cnf')
        count=count_models(n,f)
        status,key,num,branches,fixed=probe(n,f)
        assert status==('SAT' if count else 'UNSAT')
        exact,stats=solve_exact(n,f,cutoff=5)
        assert (exact is not None)==(count>0)
        if count:
            assert verify(f,exact) and verify(f,key)
        if count==1:
            assert exact==key
        case=dict(solutions=count,status=status,key=text_bits(key,n) if count else None,
                  groups=num,branches=branches,committed=fixed,capped_exact=vars(stats))
        results[name]=case
        if name in ('S','U'):
            tested={}
            for j in range(4):
                tested[j]=0
                for fixed_set in combinations(range(1,n+1),j):
                    tested[j]+=1
                    # Stop a failed strict test at the first inconclusive row.
                    for bits in product((0,1),repeat=j):
                        trial=branch(n,f,dict(zip(fixed_set,bits)),strict=True)
                        if trial.status=='unknown':
                            break
                    else:
                        assert fixed_set==(1,2,5)
                        break
            assert tested=={0:1,1:31,2:465,3:3}
            case['strict_sets_tested']=tested
            cells=panel(n,f,[1,2,5],strict=True)
            assert [i for i,r in cells if r.status!='contradiction']==(['010'] if name=='S' else [])
            case['strict_125']={i:dict(status=r.status,rank=r.linear_rank,
                key=text_bits(r.key,n) if r.key is not None else None) for i,r in cells}
            assert cells[2][1].key==key
        print(name,case['solutions'],case['status'],case['key'],flush=True)
    write('examples',results)


def test_family(full=False):
    cert=local_certificates()
    n,f=family(4)
    assert (n,f)==read_cnf('instances/blocks28.cnf')
    core=[c for c in f if all(abs(i)<=4 for i in c)]
    assert sum(verify(core,i) for i in range(16))==11
    count=count_models(n,f)
    assert count==11*7**4==26411
    for b,chunk in [('0','010101'),('1','101010'),('0','010000')]:
        assert verify(f,int((b*4+chunk*4)[::-1],2))
    trace=[]
    key,stats=solve_exact(n,f,trace=trace)
    assert verify(f,key) and stats.table_rows==351 and stats.width==5
    sizes={}
    for r in range(4,14):
        nr,fr=family(r)
        _,st=solve_exact(nr,fr)
        assert st.width>=r-1
        sizes[r]=vars(st)
    write('blocks',dict(local=cert,solutions=count,key=text_bits(key,n),
                        full_table=vars(stats),trace=trace,scaling=sizes))
    if full:
        status,k,groups,branches,fixed=probe(n,f)
        assert status=='UNKNOWN' and not fixed and k is None
        assert groups==sum(comb(n,i) for i in range(4))==3683
        assert branches==sum((1<<i)*comb(n,i) for i in range(4))==27777
        write('scan',dict(status=status,groups=groups,branches=branches,committed=fixed))


def test_random():
    metrics={}
    with open('results/sample.csv','w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['n','index','models','probe','groups','branches','table_width','table_rows','key'])
        for seed,sizes in [(20261213,range(4,10)),(20261214,[10,12,14,16])]:
            rng=Random(seed)
            for n in sizes:
                pool=[tuple(a*b for a,b in zip(t,s)) for t in combinations(range(1,n+1),3)
                      for s in product((-1,1),repeat=3)]
                cnt=Counter()
                for i in range(1,101):
                    f=rng.sample(pool,4*n)
                    m=count_models(n,f)
                    status,key,num,branches,_=probe(n,f)
                    cnt[status]+=1
                    assert status=='UNKNOWN' or (status=='SAT' and verify(f,key) and m) or (status=='UNSAT' and not m)
                    x,st=solve_exact(n,f)
                    assert (x is not None)==bool(m)
                    if x is not None: assert verify(f,x)
                    if m==1 and key is not None: assert key==x
                    w.writerow([n,i,m,status,num,branches,st.width,st.table_rows,
                               text_bits(x,n) if m else ''])
                metrics[n]=dict(cnt)
                print(n,metrics[n],flush=True)
                out.flush()
    write('sample',metrics)


def edge_tests():
    for n,f in [(0,[]),(0,[()]),(4,[()]),(1,[(-1,)]),(4,[]),(3,[(1,),(-1,)]),
                (5,[(1,3),(-3,4),(-4,),(5,)])]:
        m=count_models(n,f)
        for cut in [None,0,1]:
            x,st=solve_exact(n,f,cut)
            assert (x is not None)==bool(m)
            if m:assert verify(f,x)
        assert probe(n,f)[0]==('SAT' if m else 'UNSAT')
    print('Edge cases checked',flush=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions for testing.')
    Path('results').mkdir(exist_ok=True)
    for job in (sys.argv[1:] or ['edge','examples','blocks','sample','scan']):
        {'edge':edge_tests,'examples':test_known,'blocks':test_family,
         'sample':test_random,'scan':lambda:test_family(True)}[job]()
