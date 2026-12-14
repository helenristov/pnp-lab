"""Structured examples, independent small enumerations, derived test instances."""
from collections import Counter
from itertools import combinations, product
from math import comb
from random import Random
import json
from safe_groups import (read_cnf, reduce_lock, verify, describe, variables,
                         find_group, bit_string, deferrable)
from design import (HERE, PRIVATE, blocks, equal_ring, named, renamed, triangles,
                    windows, wrap)
from boundary import report
from solve import solve
from oracle import audit, exact, exhaustive_counts


def save(out, name, obj):
    (out / (name+'.json')).write_text(json.dumps(obj, indent=2)+'\n',encoding="utf-8")


def threshold(out):
    n,f=blocks(4)
    assert (n,f)==read_cnf(HERE/'instances/blocks28.cnf')
    models,_=exact(f,range(1,n+1))
    assert models==26411
    raw=exhaustive_counts(n,f,5)
    assert [r['autarkies'] for r in raw]==[0,0,0,0,20]
    private=exhaustive_counts(6,PRIVATE,6)
    assert [r['autarkies'] for r in private]==[0,0,0,0,6,8]
    good={-5,6,-7,-8,-9}
    assert all(any(x in good for x in c) for c in f[4:22])
    # Audit the walkthrough using counts that never enter the search.
    walkthrough = {}
    for word in ('01000', '01010'):
        fixed = [i if bit == '1' else -i for i, bit in enumerate(word, 5)]
        key_count = exact(f+[(lit,) for lit in fixed],range(1,n+1))[0]
        settled = sum(any(x in fixed for x in c) for c in f[4:22])
        walkthrough[word] = dict(settled=settled, keys=key_count)
    assert walkthrough == {'01000': dict(settled=18, keys=7546),
                           '01010': dict(settled=17, keys=3773)}
    local=[]
    for gate in (0,1):
        local.append(sum(verify(f[4:22],{1:gate,**dict(zip(range(5,11),word))})
                         for word in product((0,1),repeat=6)))
    assert local==[7,7]
    for cap in (1,2,3,4,5):
        result=reduce_lock(n,f,cap)
        audit(n,f,result,cap,models,{})
        assert bool(result.rest)==(cap<5)
    run=describe(n,f,5,False)
    assert run['group_nodes']==671 and run['key']=='1100010000010000010000010000'
    rng=Random(10817)
    attempts=[]
    for _ in range(100):
        g=renamed(n,f,rng)
        assert find_group(g,4)[0] is None
        rec=describe(n,g,5,False)
        assert rec['status']=='SAT'
        attempts.append(rec['group_nodes'])
    scaling=[]
    for r in (3,4,8,16,32):
        k,g=blocks(r)
        assert not find_group(g,4)[0]
        rec=describe(k,g,5,False)
        assert rec['status']=='SAT'
        scaling.append({name:rec[name] for name in ('dials','clauses','group_nodes','status','key')})
    save(out,'threshold',dict(solutions=models,walkthrough=walkthrough,private=private,per_gate=local,all_groups=raw,
                              trace=run,renaming_seed=10817,renaming_nodes=attempts,scaling=scaling))


def full_word(n,f,bits):
    return all(any(bits[abs(x)-1] == (x>0) for x in c) for c in f)


def outside_is_forest(n,S):
    # Check cycle-freedom without using the parity clauses or the rank test.
    parent = list(range(n+1))
    def root(i):
        while i != parent[i]:
            i = parent[i]
        return i
    for pos,(u,v) in enumerate(combinations(range(n+1),2)):
        if not (S>>pos)&1:
            a,b=root(u),root(v)
            if a==b:
                return False
            parent[a]=b
    return True


def every_support(n):
    """All supports on the pure triangle system. No rank calculation or solver."""
    N,clauses=triangles(n,[])
    good=Counter()
    checked=Counter()
    # Bit i indexes the ith clause. A word is acceptable on a support S
    # if and only if it violates none of the clauses meeting S.
    violations=[]
    for index in range(1<<N):
        bad=0
        for j,c in enumerate(clauses):
            if not any(((index>>(abs(x)-1))&1)==(x>0) for x in c):
                bad |= 1<<j
        violations.append(bad)
    for S in range(1,1<<N):
        mask=sum(1<<j for j,c in enumerate(clauses) if any(S>>(abs(x)-1)&1 for x in c))
        boundary={i & ~S for i,bad in enumerate(violations) if not bad & mask}
        size=S.bit_count()
        checked[size]+=1
        assert (len(boundary)==1<<(N-size)) == outside_is_forest(n,S)
        if len(boundary)==1<<(N-size):
            good[size]+=1
    assert min(good)==N-n and good[N-n]==(n+1)**(n-1)
    assert sum(checked.values())==(1<<N)-1
    return dict(originals=n,dials=N,tested=dict(sorted(checked.items())),
                passed=dict(sorted(good.items())),minimum=min(good))


def local(out):
    rows={}
    for name,(n,f) in named():
        fixed=describe(n,f,5,False)
        flexible=describe(n,f,5,True)
        table=report(n,f)
        combo=solve(n,f)
        if name.startswith('xor'):
            count=1<<((n+1)//2)
            assert fixed['status']=='UNKNOWN' and flexible['status']=='SAT'
        elif name.endswith('55'):
            source=read_cnf(HERE/'instances'/(name[0]+'.cnf'))[1]
            assert reduce_lock(n,f,5).rest==source
            count=exact(source,range(1,32))[0]*7**4
        else:
            count=exact(f,range(1,n+1))[0]
        if name.startswith('equal'):
            assert count==2 and combo['status']=='UNKNOWN'
        answer=None
        if name in ('S','U','S55','U55','A','B','lab','twin','ring','ringB','blocks28'):
            answer=solve(n,f,5,2)
            assert answer['status']==('SAT' if count else 'UNSAT')
        for result in (fixed,flexible,table,combo,answer):
            if result and result['key'] is not None:
                assert count and full_word(n,f,list(map(int,result['key'])))
        rows[name]=dict(solutions=count,fixed=fixed,defer=flexible,boundary=table,
                        full=combo,with_probe=answer)
    n,f = read_cnf(HERE/'instances/equal6.cnf')
    assert (n,f) == equal_ring(6)
    keys = [''.join(map(str,w)) for w in product((0,1),repeat=n) if full_word(n,f,w)]
    assert keys == ['000000','111111']
    larger = solve(n,f,cap=6)
    assert rows['equal6']['full']['status'] == 'UNKNOWN'
    assert larger['status'] == 'SAT' and larger['key'] in keys
    rows['equal6'].update(verified_keys=keys, with_cap_six=larger)
    save(out,'controls',rows)


def augmented(out):
    base=blocks(4)
    results={}
    cases={'plain244':wrap(*base,8,False),'linked244':wrap(*base,8),
           'windows106':windows(*base),'triangles406':triangles(*base)}
    rng=Random(58217)
    for name,(n,f) in cases.items():
        fixed=describe(n,f,5,False)
        assert fixed['status']=='UNKNOWN' and not fixed['steps']
        one=deferrable(f)
        assert (one is not None)==(name=='plain244')
        tables=report(n,f)
        algebra=solve(n,f)
        assert algebra['status']=='SAT'
        if name=='linked244':
            assert tables['tables']==27 and tables['table_dials']==216
        if name=='triangles406':
            assert tables['tables']==0 and tables['status']=='UNKNOWN'
            assert algebra['xor_private']==algebra['xor_rank']==378 and algebra['xor_removed']==14616
        key=list(map(int,algebra['key']))
        assert full_word(n,f,key) and full_word(28,base[1],key[:28])
        record=dict(fixed=fixed,first_single_deferral=one,boundary=tables,combined=algebra)
        if name in ('triangles406','linked244'):
            shuffled=[]
            for _ in range(5):
                g=renamed(n,f,rng)
                result=solve(n,g)
                assert result['status']=='SAT' and full_word(n,g,list(map(int,result['key'])))
                shuffled.append(result['group_nodes'])
            record['renamed_group_nodes']=shuffled
        results[name]=record
    # Exhaust the K3, K4 and K5 edge assignments, including all response supports.
    results['enumeration']=[every_support(n) for n in (2,3,4)]
    results['rename_seed']=58217
    for name in ('S','U'):
        n,f=triangles(*read_cnf(HERE/'instances'/(name+'.cnf')))
        assert n==496 and len(f)==19995
        first=solve(n,f)
        assert first['status']=='UNKNOWN' and first['residual_variables']==31
        combined=solve(n,f,5,2)
        assert combined['status']==('SAT' if name=='S' else 'UNSAT')
        results[name+'496']=dict(reduction=first,with_probe=combined)
    save(out,'transforms',results)


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    for fn in (threshold,local,augmented):
        fn(out)
        print('Verified',fn.__name__,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Remove -O and enable assertions.')
    run(HERE/'results')
