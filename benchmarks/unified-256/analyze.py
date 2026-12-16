"""Re-audit every measured row and compute paired summaries. See README for estimands."""
import argparse, collections, csv, json, math, random, statistics, tempfile
from pathlib import Path
import numpy as np
from locklab import HOME, FIELDS
from satlib import digest, load, SIZES

METHODS=('baseline','improved','m22','g42')
RIVALS=('baseline','m22','g42')
B=10000
BSEED=150250
THRESHOLDS=[10,20,50,100,200,500,1000,2000,5000]

def require(ok,why):
    if not ok: raise ValueError(why)

def read(p):
    with p.open() as f: return list(csv.DictReader(f))

def save(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})

def validate(d,archives):
    cfg=json.loads((d/'system.json').read_text())
    for filename,h in cfg['source_sha256'].items():
        require(digest((HOME/filename).read_bytes())==h,'Source differs from timed build '+filename)
    require(not cfg['smoke'] and tuple(cfg['methods'])==METHODS,'Full benchmark only')
    with tempfile.TemporaryDirectory() as tmp:
        cases=load(archives,Path(tmp))
        require(read(d/'manifest.csv')==read(Path(tmp)/'manifest.csv'),'Inputs differ')
    rng=random.Random(cfg['seed'])
    table={}
    for rep in range(1,cfg['rounds']+1):
        ids=sorted(cases); rng.shuffle(ids)
        for k in ids: table[k,rep]=rng.sample(METHODS,len(METHODS))
    by=collections.defaultdict(dict)
    pin={}
    sat=unsat=0
    for r in read(d/'timings.csv'):
        k,m,rep,pos,cpu=r['id'],r['solver'],int(r['round']),int(r['position']),int(r['cpu_id'])
        n,f,expected=cases[k]
        require(1<=pos<=len(METHODS) and table[k,rep][pos-1]==m,'Schedule '+k)
        require(cpu in cfg['cpus'] and cpu==pin.setdefault((k,rep),cpu),'CPU changed within block')
        require(int(r['n'])==n and r['answer']==r['expected']==expected,'Incorrect answer '+k)
        require(rep not in by[k,m] and int(r['wall_ns'])>0 and int(r['cpu_ns'])>0,'Invalid row')
        if expected=='SAT':
            key=r['key']
            require(len(key)==n and set(key)<=set('01') and r['verified_sat']=='1','Invalid key '+k)
            require(all(any(key[abs(x)-1]==('1' if x>0 else '0') for x in c) for c in f),'Wrong model '+k)
            sat+=1
        else:
            require(not r['key'] and not r['verified_sat'],'UNSAT with model')
            unsat+=1
        by[k,m][rep]=r
    require(len(by)==len(cases)*len(METHODS) and all(len(v)==cfg['rounds'] for v in by.values()),'Unfinished run')
    for (k,m),calls in by.items():
        if m in METHODS[:2]:
            for field in FIELDS+['key']:
                require(len({r[field] for r in calls.values()})==1,'Work mismatch '+k+' '+field)
    print(f'{len(cases)} cases, {sat+unsat} correct timed calls, {sat} validated keys, {unsat} UNSAT calls matched labels.')
    print('All formula identities, input hashes, solver orders, within-block CPU pins and Unified counters verified.')
    return cfg, cases, by

def summarize(d,cfg,cases,by):
    # The unit is one formula. Repeats reduce timing noise, never increase n.
    order=sorted(cases)
    medians=[]
    for k in order:
        n,f,label=cases[k]
        row=dict(id=k,n=n,answer=label)
        for m in METHODS:
            calls=by[k,m]
            for clock in ('cpu','wall'):
                row[m+'_'+clock+'_ms']=statistics.median(int(x[clock+'_ns']) for x in calls.values())/1e6
            if m in METHODS[:2]:
                for field in ('nodes','splits','probes','signed_links','parity_equations','reductions','binary_clauses','single_repairs','separator_choices'):
                    row[m+'_'+field]=int(calls[1][field])
        medians.append(row)
    save(d/'medians.csv',medians)
    labels=np.array([row['answer'] for row in medians])
    sizes=np.array([row['n'] for row in medians])
    times={clock:np.array([[x[m+'_'+clock+'_ms'] for m in METHODS] for x in medians]) for clock in ('cpu','wall')}
    work={m:{field:np.array([int(by[k,m][1][field]) for k in order]) for field in FIELDS} for m in METHODS[:2]}
    rng=np.random.default_rng(BSEED)
    # Stratify by size and label. The same draw selects all four timings.
    # First sum within a stratum, then combine sums across strata.
    draws={}
    for n in SIZES:
        for lab in ('SAT','UNSAT'):
            y=times['cpu'][(sizes==n)&(labels==lab)]
            draws[n,lab]=np.vstack([y[rng.integers(len(y),size=(500,len(y)))].sum(axis=1) for _ in range(B//500)])
    scores=[]; pairs=[]; reps=[]; intervals={};group_work=[];trends=[]
    def ci(a): return [float(x) for x in np.quantile(a,[.025,.975])]
    for n in (*SIZES,'all'):
        for label in ('both','SAT','UNSAT'):
            mask=((sizes==n) if n!='all' else sizes>0)&((labels==label) if label!='both' else labels!='')
            indexes=np.nonzero(mask)[0]
            common={'n':n,'answer':label,'cases':len(indexes)}
            boot=sum(z for (a,b),z in draws.items() if a in (n,) or n=='all' if b==label or label=='both')
            for m in METHODS[:2]:
                val=work[m]
                group_work.append(dict(**common,solver=m,**{f:int(v[mask].sum()) for f,v in val.items() if f!='max_depth'},
                                       largest_depth=int(val['max_depth'][mask].max())))
            for clock,arr in times.items():
                t=arr[mask]
                y=t[:,1]
                for idx,m in enumerate(METHODS):
                    x=t[:,idx]
                    p50,p90,p95,p99=np.percentile(x,[50,90,95,99])
                    scores.append(dict(**common,clock=clock,solver=m,mean_ms=x.mean(),total_ms=x.sum(),
                                       median_ms=p50,p90_ms=p90,p95_ms=p95,p99_ms=p99,max_ms=x.max(),
                                       fastest=int((x==t.min(axis=1)).sum()),
                                       **{'within_'+str(ms)+'ms':int((x<=ms).sum()) for ms in THRESHOLDS}))
                    if m=='improved':continue
                    ratio=x.sum()/y.sum()
                    pair=dict(**common,clock=clock,against=m,speedup=ratio,saving_pct=100*(1-1/ratio),
                              improved_wins=int((y<x).sum()),ties=int((x==y).sum()),improved_losses=int((y>x).sum()),
                              median_ratio=np.median(x/y),geomean_ratio=np.exp(np.log(x/y).mean()),
                              gain_low='',gain_high='',speedup_low='',speedup_high='')
                    if clock=='cpu':
                        ratios=boot[:,idx]/boot[:,1]
                        gains=100*(1-1/ratios)
                        intervals[n,label,m]=gains
                        pair['gain_low'],pair['gain_high']=ci(gains)
                        pair['speedup_low'],pair['speedup_high']=ci(ratios)
                    pairs.append(pair)
                for rep in range(1,cfg['rounds']+1):
                    total=[sum(int(by[order[j],m][rep][clock+'_ns']) for j in indexes)/1e6 for m in METHODS]
                    reps.append(dict(**common,clock=clock,round=rep,**{m+'_total_ms':x for m,x in zip(METHODS,total)},
                                     **{m+'_ratio':total[METHODS.index(m)]/total[1] for m in RIVALS}))
    for label in ('both','SAT','UNSAT'):
        for m in RIVALS:
            for a,b in [(150,250),(150,175),(175,200),(200,225),(225,250)]:
                low,high=ci(intervals[b,label,m]-intervals[a,label,m])
                def gain(n):
                    return next(x['saving_pct'] for x in pairs if x['n']==n and x['answer']==label and x['clock']=='cpu' and x['against']==m)
                trends.append(dict(answer=label,against=m,start=a,end=b,delta_pp=gain(b)-gain(a),low_pp=low,high_pp=high))
    for name,data in [('scores',scores),('comparisons',pairs),('work',group_work),('rounds',reps),('trends',trends)]:
        save(d/(name+'.csv'),data)
    print('Rows by size, in ms of CPU time. Columns are baseline, improved, MiniSat and Glucose.')
    for n in (*SIZES,'all'):
        a=[x for x in scores if x['n']==n and x['clock']=='cpu' and x['answer']=='both']
        print(n,*(round(x['mean_ms'],3) for x in a))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HOME/'results')
    p.add_argument('--archives',type=Path,default=HOME/'archives')
    o=p.parse_args()
    summarize(o.out,*validate(o.out,o.archives))
