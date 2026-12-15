"""Pair Note 15 and the archived Unified solver. Run with Python 3.12."""
import argparse,sys,time,gzip,json,csv,os,importlib.util,tempfile,platform
from pathlib import Path
from itertools import product,combinations
from hashlib import sha256
from statistics import median
from random import Random
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'experiments/repetition'))
import fixtures,fold,cnf
LIMIT=128
CHECK={
'locklab.cpp':'c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b',
'locklab.py':'cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a',
'bounds.py':'c4f75a386cfcddfcc12ca6e607a11f9f6a71c328c1f68153c08df6bdf910199c',
'../data/inputs.jsonl.gz':'759621ed9067ec3bf0ea660696a374d7af9465a4977d2d4e88e3dca02f2be860',
'../data/labels.csv':'52ade7b6ab8982f80fa42cf998be3210b420fff437318df281dd403abf4f9b0c'}
def pilot(src,tmp,cap):
    # Build separate source files. A sentinel requests a new attempt on the
    # original input. It can never stand for a decision.
    f=(src/'locklab.cpp').read_text()
    p=(src/'locklab.py').read_text()
    where='++stats[SPLITS];'
    assert f.count(where)==1
    f=f.replace(where,f'if(stats[SPLITS]>={cap}) throw Budget{{}}; '+where)
    f=f.replace('struct Engine {','struct Budget {};\nstruct Engine {')
    f=f.replace('bool sat=e.solve();','bool sat; try { sat=e.solve(); } catch (Budget&) { return -2; }')
    p=p.replace('if res not in (0, 1):','if res == -2: return None\n        if res not in (0, 1):')
    (tmp/'locklab.cpp').write_text(f)
    path=tmp/'pilot.py'
    path.write_text(p)
    spec=importlib.util.spec_from_file_location('capped',path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj.Solver()


def repeated(k,kind):
    _,f=bounds.make(0,True)
    if kind=='linked':return bounds.make(k,True)
    size={'cross':6,'onehot':3,'sparse':4}[kind]
    for j in range(k):
        v=6+j*size
        prev=1 if not j else v-size
        for ids in combinations(range(v,v+size),3):
            if kind=='cross':
                if ids[0]<v+3<=ids[-1]:
                    f.extend([ids,tuple(-x for x in ids)])
            else:
                for w in product([0,1],repeat=3):
                    if (sum(w)!=1 if kind=='onehot' else sum(w)>=2):
                        f.append(tuple(-i if b else i for i,b in zip(ids,w)))
        f.append((v if kind=='cross' else -v,-(v+1),prev))
    return 5+size*k,f


def cases(src):
    # A negative has all 20 NAE core clauses. Remove the all-positive
    # (1,2,3) to make the paired, satisfiable control.
    for kind,k in [('linked',16),('onehot',8),('sparse',8),('cross',8),('cross',12),('cross',14)]:
        n,f=repeated(k,kind)
        assert f[0]==(1,2,3) and len(f)==len(set(f))
        key=[0,0,0,0,1,1]+({'linked':[0]*4,'cross':[0,0,0,1,1,1],'onehot':[1,0,0],'sparse':[0]*4}[kind]*k)
        assert cnf.satisfies(f[1:],key)
        if kind=='cross':
            assert bounds.rewrite(n,f)[0]==f
        for seed in ([0,16001,16002,16003,16004,16005,16006] if (kind,k)==('cross',14) else [0]):
            for yes in (0,1):
                a=fixtures.scrambled(n,f[yes:],seed)[1] if seed else f[yes:]
                yield f'{kind}-{k}-{seed}-{yes}',f'{kind}-{k}',n,a,'SAT' if yes else 'UNSAT',('unified','blocks','uncached','rewrite','pilot')
    for name,b,h,yes,seed in fixtures.early():
        n,f=fixtures.scrambled(*fixtures.grid(b,lambda *_:h),seed)
        if n<=128:
            yield name,'grid',n,f,'SAT' if yes else 'UNSAT',('unified','blocks','pilot','uncached')
    files=src.parent/'data'
    with (files/'labels.csv').open() as stream:
        truth={r['case']:r['expected'] for r in csv.DictReader(stream)}
    with gzip.open(files/'inputs.jsonl.gz','rt') as stream:
        for name,fam,n,f in map(json.loads,stream):
            yield name,'archive',n,f,truth[name],('unified','pilot')


def hybrid(full,timed,n,f):
    r=timed.solve(n,f)
    if r is not None:
        return r,'first'
    r=fold.solve(n,f)
    if r['status']!='OUTSIDE':
        return r,'blocks'
    return full.solve(n,f),'restart'


def call(mode,n,f):
    if mode=='unified':return U.solve(n,f),'full'
    if mode=='pilot':return hybrid(U,P,n,f)
    if mode=='rewrite':
        g,rep=bounds.rewrite(n,f)
        r=U.solve(n,g)
        if r['status']=='SAT':
            r['key']=bounds.expand(n,r['key'],rep)
            assert cnf.satisfies(f,[0]+list(map(int,r['key'])))
        return r,'rewrite'
    return fold.solve(n,f,caching=mode=='blocks'),'standalone'


def run(src,out,rounds):
    tasks=list(cases(src))
    for n in (3,80):
        for engine in (U,P):
            assert engine.solve(n,[(1,2,3)])['status']=='SAT'
    # Explicitly exercise both sentinels with a forced zero split allowance.
    with tempfile.TemporaryDirectory() as d:
        smoke=pilot(src,Path(d),0)
        routes=set()
        for case,fam,n,f,y,modes in tasks:
            ans,path=hybrid(U,smoke,n,f)
            assert ans['status']==y
            routes.add(path)
            if len(routes)==3:break
        assert routes=={'restart','blocks','first'},routes
    r=Random(160001)
    groups=defaultdict(list)
    metrics={}
    spec={}
    with gzip.open(out/'calls.csv.gz','wt',newline='') as handle:
        tab=csv.writer(handle,lineterminator='\n')
        tab.writerow(['case','round','position','mode','ns','status','route','splits','hits','local_trials','key'])
        for run in range(rounds):
            r.shuffle(tasks)
            for case,fam,n,f,y,modes in tasks:
                if not run:
                    ref=fold.solve(n,f) if fam=='archive' else None
                    if ref:assert ref['status'] in (y,'OUTSIDE')
                    spec[case]=(fam,n,len(f),y,sha256(cnf.dimacs(n,f)).hexdigest(),ref['status'] if ref else '')
                order=list(modes)
                r.shuffle(order)
                for pos,mode in enumerate(order):
                    t=time.perf_counter_ns()
                    a,path=call(mode,n,f)
                    dur=time.perf_counter_ns()-t
                    assert a['status']==y,(case,mode,y,a['status'])
                    w=a.get('key') or ''
                    if y=='SAT':
                        assert len(w)==n and set(w)<={'0','1'} and cnf.satisfies(f,[0]+list(map(int,w)))
                    else:
                        assert not w
                    stat=(path,a.get('work',{}).get('splits',''),a.get('hits',''),a.get('local_trials',''))
                    assert stat==metrics.setdefault((case,mode),stat)
                    groups[case,mode].append(dur)
                    tab.writerow([case,run+1,pos+1,mode,dur,y,*stat,w])
            print('round',run+1,'complete',flush=True)
    with (out/'per_case.csv').open('w',newline='') as handle:
        tab=csv.writer(handle,lineterminator='\n')
        tab.writerow(['case','family','n','m','expected','digest','blocks_archive','mode','median_ms','route','splits','hits','local_trials'])
        for case,mode in sorted(groups):
            tab.writerow([case,*spec[case],mode,median(groups[case,mode])/1e6,*metrics[case,mode]])
    print('Total timed calls',sum(map(len,groups.values())))
    for fam in sorted({v[0] for v in spec.values()}):
        for y in ['SAT','UNSAT','all'] if fam in ('archive','grid') else ['SAT','UNSAT']:
            caseset=[t for t in spec if spec[t][0]==fam and (y=='all' or spec[t][3]==y)]
            if not caseset:continue
            def ms(mode):return [median(groups[c,mode])/1e6 for c in caseset if (c,mode) in groups]
            print(fam,y,len(caseset),{m:round(median(ms(m)),4) for m in ('unified','pilot','rewrite','blocks','uncached') if ms(m)},
                'routes',Counter(metrics[c,'pilot'][0] for c in caseset),
                'block wins',sum(b<u for b,u in zip(ms('blocks'),ms('unified'))))
    print('archive pass',Counter(v[5] for v in spec.values() if v[0]=='archive'))


if __name__=='__main__':
    if not __debug__:sys.exit('Run with assertions enabled')
    cli=argparse.ArgumentParser()
    cli.add_argument('--repo',type=Path,required=True)
    cli.add_argument('--out',type=Path,default=ROOT/'rerun')
    cli.add_argument('--rounds',type=int,default=5)
    a=cli.parse_args()
    if hasattr(os,'sched_setaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    a.out.mkdir(parents=True,exist_ok=True)
    base=a.repo.resolve()/'benchmarks/unified'
    for file,h in CHECK.items():assert sha256((base/file).read_bytes()).hexdigest()==h,file
    sys.path.insert(0,str(base))
    import bounds,locklab
    print('Python',platform.python_version(),platform.machine(),'split cap',LIMIT,flush=True)
    with tempfile.TemporaryDirectory() as d:
        U=locklab.Solver()
        P=pilot(base,Path(d),LIMIT)
        run(base,a.out,a.rounds)
