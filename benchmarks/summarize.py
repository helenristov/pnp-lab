"""Build auditable CSV tables and a self-contained scorecard from verified logs."""
import csv, gzip, math, json, sys
from collections import Counter,defaultdict
from itertools import combinations
from statistics import mean,median
from pathlib import Path
from cases import HERE,DATA,csv_rows,save_csv
NAMES={'direct':'LockLab Direct','xor-direct':'LockLab: Parity + Direct','repairs':'LockLab Repairs','xor-repairs':'LockLab Parity + Repairs',
       'minisat22':'MiniSat 2.2','glucose42':'Glucose 4.2.1','cadical300':'CaDiCaL 3.0.0','kissat404':'Kissat 4.0.4','cms':'CryptoMiniSat 5.18.1'}
def rounded(x):return round(x,6) if x is not None else ''
def med(values):return median(values) if values else None
def groups(cases):
    yield 'All',cases
    for family in ('SATLIB','Parity','Mixed'):
        group=[d for d in cases if d[1]==family]
        yield family,group
        for goal in ['SAT','UNSAT']:
            yield family+' '+goal,[d for d in group if d[3]==goal]
        if family!='SATLIB':
            for n in (24,36,48,60):
                sub=[d for d in group if d[2]==n]
                yield family+' '+str(n),sub
                for goal in ['SAT','UNSAT']:
                    yield family+' '+str(n)+' '+goal,[d for d in sub if d[3]==goal]
def open_runs(folder):
    """The stored log is compressed. Fresh benchmark runs create a plain CSV."""
    packed = folder / 'runs.csv.gz'
    if packed.exists():
        return gzip.open(packed, 'rt', encoding='ascii', newline='')
    return (folder / 'runs.csv').open(encoding='ascii', newline='')


def aggregate(out, destination=None, quiet=False):
    """Read a run and optionally write all summaries to a different directory."""
    target = destination or out
    env=json.loads((out/'environment.json').read_text())
    reps,timeout=env['repeats'],env['timeout_s']
    assert set(env['versions'])==set(NAMES) and not env['smoke']
    calls=defaultdict(list)
    with open_runs(out) as data:
        for row in csv.DictReader(data):
            assert row['status'] in (row['expected'],'UNKNOWN','TIMEOUT')
            calls[row['case'],row['solver']].append((row['status'],int(row['ns'] or 0),row['path']))
    result=[];detail=[]
    for item,lab in zip(csv_rows(DATA/'manifest.csv'),csv_rows(DATA/'labels.csv'),strict=True):
        tag=item['case'];assert tag==lab['case']
        n=int(item['n']);family=item['family'];want=lab['expected']
        row=[tag,family,n,want,[]]
        for name in NAMES:
            data=calls[tag,name]
            assert len(data)==reps
            counts=Counter(status for status,_,_ in data)
            u=counts['UNKNOWN'];t=counts['TIMEOUT']
            phase=sum(path=='xor' for _,_,path in data)
            mid=median(ns for _,ns,_ in data) if not u+t else None
            score=sum(ns if s==want else int(2e9*timeout) for s,ns,_ in data)
            row[-1].append([mid,score,u,t,phase])
            detail.append(dict(case=tag,family=family,n=n,expected=want,solver=name,
                               solved_all=int(mid is not None),unknown_calls=u,timeout_calls=t,xor_decisions=phase,
                               median_ms=rounded(mid/1e6 if mid is not None else None),par2_mean_ms=rounded(score/reps/1e6)))
        result.append(row)
    assert len(result)==2160 and len(calls)==len(detail)
    save_csv(target/'by_case.csv',detail)
    summaries=[];pairs=[]
    for title,grp in groups(result):
        if not grp:continue
        for j,solver in enumerate(NAMES):
            xs=[d[4][j] for d in grp]
            ts=sorted(m/1e6 for m,_,_,_,_ in xs if m is not None)
            summary=dict(group=title,solver=solver,cases=len(xs),solved_all=len(ts),
                         SAT=sum(d[3]=='SAT' and d[4][j][0] is not None for d in grp),
                         UNSAT=sum(d[3]=='UNSAT' and d[4][j][0] is not None for d in grp),
                         unknown_cases=sum(x[2]>0 for x in xs),timeout_cases=sum(x[3]>0 for x in xs),
                         unknown_calls=sum(x[2] for x in xs),timeout_calls=sum(x[3] for x in xs),
                         xor_decided_all=sum(x[4]==reps for x in xs),
                         median_solved_ms=rounded(med(ts)),mean_solved_ms=rounded(mean(ts) if ts else None),
                         p90_solved_ms=rounded(ts[math.ceil(.9*len(ts))-1] if ts else None),
                         par2_mean_ms=rounded(sum(x[1] for x in xs)/reps/len(xs)/1e6))
            summaries.append(summary)
        for (i,a),(j,b) in combinations(enumerate(NAMES),2):
            both=[(d[4][i][0],d[4][j][0]) for d in grp if d[4][i][0] is not None and d[4][j][0] is not None]
            pairs.append(dict(group=title,A=a,B=b,both_solved=len(both),
                              A_faster=sum(x<y for x,y in both),B_faster=sum(x>y for x,y in both),
                              ties=sum(x==y for x,y in both),
                              median_A_over_B=rounded(med([x/y for x,y in both]))))
    save_csv(target/'summary.csv',summaries)
    save_csv(target/'paired.csv',pairs)
    tpl=HERE/'report-template.html'
    if tpl.exists():
        payload=json.dumps(dict(names=NAMES,cases=result,reps=reps,timeout=timeout),separators=(',',':'))
        template = tpl.read_text(encoding='utf8')
        if reps != 5:
            template = template.replace('<span id="rounds">five</span> rounds',
                                        f'<span id="rounds">{reps}</span> round' + ('s' if reps != 1 else ''))
        (target/'Lock-Lab-Scorecard.html').write_text(template.replace(
            'in each of @@ROUNDS@@ rounds.', 'in each of five rounds.' if reps == 5 else
            ('in one round.' if reps == 1 else f'in each of {reps} rounds.')).replace('/*PAYLOAD*/',payload),encoding='utf8',newline='\n')
    if quiet:return
    for row in summaries:
        if row['group'] in ('All','SATLIB','Parity','Mixed'):
            print(*(row[key] for key in ('group','solver','solved_all','unknown_cases','timeout_cases','median_solved_ms','par2_mean_ms')))
if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions when summarizing the benchmark.')
    aggregate(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
