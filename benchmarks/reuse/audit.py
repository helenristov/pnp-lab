"""Grade recorded answers and summarize workload without timing the solvers."""
from pathlib import Path
import csv,gzip,sys,collections,argparse,itertools
import compare as c

if not __debug__:sys.exit("Use assertions")
p=argparse.ArgumentParser()
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--data',type=Path,default=Path('results'))
args=p.parse_args()
src=args.repo.resolve()/'benchmarks/unified'
for file,h in c.CHECK.items():assert c.sha256((src/file).read_bytes()).hexdigest()==h,file
sys.path.insert(0,str(src))
import bounds
c.bounds=bounds
items={t[0]:t[1:] for t in c.cases(src)}
per={(t['case'],t['mode']):t for t in csv.DictReader((args.data/'per_case.csv').open())}
assert len(items)==2440 and len(per)==5464
timings=collections.defaultdict(dict)
with gzip.open(args.data/'calls.csv.gz','rt') as f:
    for row in csv.DictReader(f):
        case=row['case']
        pair=case,row['mode']
        meta=per[pair]
        family,n,formula,y,modes=items[case]
        assert family==meta['family'] and row['mode'] in modes
        assert y==meta['expected']==row['status']
        for field in ('splits','route','hits','local_trials'):
            assert row[field]==meta[field]
        w=row['key']
        if y=='SAT':
            assert len(w)==n and set(w)<={'0','1'}
            assert all(any(w[abs(x)-1]==('1' if x>0 else '0') for x in clause) for clause in formula)
        else:assert not w
        j=int(row['round'])
        assert j not in timings[pair]
        timings[pair][j]=int(row['ns'])
assert timings.keys()==per.keys()
for pair,runs in timings.items():
    assert c.median(runs.values())/1e6==float(per[pair]['median_ms'])
    family,n,formula,y,modes=items[pair[0]]
    assert c.sha256(c.cnf.dimacs(n,formula)).hexdigest()==per[pair]['digest']
    assert len(runs)==len(timings[next(iter(per))])
print('Checked',len(items),'formulas and',sum(map(len,timings.values())),'timed calls.')
n,f=c.repeated(1,'cross')
assert [t for t in itertools.product((0,1),repeat=6) if c.cnf.satisfies(f[20:-1], [0]*6+list(t))]==[(0,0,0,1,1,1),(1,1,1,0,0,0)]
for k in (1,2,4,8,12,14):
    n,f=c.repeated(k,'cross')
    for y in (0,1):
        a=c.fold.solve(n,f[y:],cap=4,width=True)
        assert a['optimum']==4 and a['status']==('SAT' if y else 'UNSAT')
        print(k,'groups',n,'dials',a['status'],'optimum',a['optimum'],'trials at cap 4',a['local_trials'])
for group in ['archive','grid','linked-16','onehot-8','sparse-8','cross-8','cross-12','cross-14']:
    for label in (['all','SAT','UNSAT'] if group in ('archive','grid') else ['SAT','UNSAT']):
        names=[case for case,(g,n,f,y,modes) in items.items() if group==g and (label==y or label=='all')]
        if not names:continue
        print(group,label,len(names))
        def ms(i,m):return float(per[i,m]['median_ms'])
        for mode in items[names[0]][-1]:
            ts=[ms(i,mode) for i in names]
            print(mode,'median',round(c.median(ts),5),'mean',round(sum(ts)/len(ts),5),
                  'faster than Unified',sum(ms(i,mode)<ms(i,'unified') for i in names),
                  'median stock/mode ratio',round(c.median(ms(i,'unified')/ms(i,mode) for i in names),3))
