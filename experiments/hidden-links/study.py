"""Controlled encodings, renamed tests, previous Lock Lab controls and proof exports."""
from collections import Counter
from itertools import combinations
from random import Random
import json
from links import HERE,read,verified,solve,write,substitute,lookup
from design import hidden,projective,padded,shuffle
from audit import exact,audit,pairset
from condition import split,signature
from safe_groups import reduce_lock

def save(out,name,obj):
    (out/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')

def finish_by_groups(n,f,result):
    # Lift the discovered classes using only their signed representatives.
    # The planted map is unavailable here.
    value=signature(n,result)
    mapping={i:(x>0 if abs(x)==n+1 else x) for i,x in enumerate(value) if i}
    reduced=substitute(f,mapping)
    peeled=reduce_lock(n,reduced,5)
    answer=None
    if not peeled.rest:
        bits={k:bool(v) for k,v in peeled.extend().items()}
        answer=''.join(str(int(t if type(t) is bool else lookup(bits,t))) for t in mapping.values())
        assert verified(f,answer)
    return dict(clauses=len(reduced),moves=len(peeled.steps),key=answer)

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    cases={}
    for name in ['equal6','A','B','S','U','lab','twin','ring','ringB','blocks28']:
        n,f=read(HERE/'instances'/(name+'.cnf'))
        gt=exact(n,f)
        levels={}
        for d in range(3):
            ans=split(n,f,d)
            audit(n,f,ans,gt)
            levels[str(d)]=ans
            if ans['status']!='UNKNOWN': break
        cases[name]=dict(n=n,m=len(f),solutions=gt[0],fixed=len(gt[1]),pairs=len(gt[2]),depths=levels)
        if name=='blocks28':
            case=finish_by_groups(n,f,levels['0'])
            assert case['key'] and case['moves']==6
            cases[name]['groups']=case
    for k in (6,12,30,60):
        n,f=padded(k)
        answers=solve(n,f)
        assert answers['pairs']==k*(k-1)//2 and answers['status']=='SAT'
        cases['padded'+str(k)]=answers
        n,f=padded(k,False)
        gt=exact(n,f)
        a=solve(n,f)
        audit(n,f,a,gt)
        assert gt[0]==k+1 and a['pairs']==0
        cases['path'+str(k)]=dict(solutions=gt[0],answer=a)
    save(out,'controls.json',cases)
    print('Verified the original locks, rings, and broken rings.',flush=True)
    # Randomized changes of labels, signs and clause order. No construction labels enter solve.
    tests=[]
    for seed in range(1000,1010):
        n,f,names=hidden(5,24,seed)
        a=solve(n,f)
        assert pairset(a['groups'])==pairset(names) and a['status']=='SAT'
        tests.append(dict(seed=seed,n=n,m=len(f),tests=a['tests'],pairs=a['pairs'],key=a['key']))
    save(out,'replicas.json',tests)
    for k,width,seed,name in [(24,48,73129,'shuffled1152'),(28,40,102131,'mixed1120')]:
        base=read(HERE/'instances/blocks28.cnf')[1] if k==28 else []
        n,f,truth=hidden(k,width,seed,base)
        assert read(HERE/'instances'/(name+'.cnf'))==(n,f)
        assert len({tuple(sorted(map(abs,c))) for c in f})==len(f)
        a=solve(n,f,proof=True)
        assert not a['forced'] and pairset(a['groups'])==pairset(truth)
        if base:
            assert a['status']=='UNKNOWN'
            done=finish_by_groups(n,f,a)
            assert done['clauses']==76 and done['key']
        else:
            assert a['status']=='SAT' and a['rounds']==1
            done=None
        save(out,name+'.json',dict(n=n,m=len(f),seed=seed,count_by_construction=26411 if base else 2**k,
             recovered=a,note04=done))
        print(name,a['status'],a['pairs'],a['tests'],'extra moves',done and done['moves'],flush=True)
    for size in (31,63,127,255):
        n,f,labels=projective(n=size)
        if n==255:assert read(HERE/'instances/projective255.cnf')==(n,f)
        assert len({tuple(sorted(p)) for c in f for p in combinations(map(abs,c),2)})==3*len(f)
        ground=exact(n,f)
        res=split(n,f,proof=True)
        assert res['before']['added']==0 and res['before']['tests']==2*n*n
        assert res['pivot']==1
        found=audit(n,f,res,ground)
        if n==255:
            assert found==32385 and ground[0]==2
            assert all(res[k]['forced']==255 for k in ('zero','one'))
        save(out,'projective'+str(size)+'.json',dict(n=n,m=len(f),seed=17455,models=ground[0],
             nonconstant_pairs=len(ground[2]),answer=res))
        print('Projective',n,len(f),ground[0],found,res['status'],flush=True)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    run(HERE/'results')
