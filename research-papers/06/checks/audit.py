"""Check fixed regression traces using only the input clauses and raw event fields."""
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ENGINES=('Unified','Unified-256','Native','Native+')
KINDS=('single','overwrite','flip','guarded')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def bits(x,n):
    return format(x, '0%db'%n)[::-1]


def pattern(s):
    return (sum(1<<i for i,c in enumerate(s) if c!='*'),
            sum(1<<i for i,c in enumerate(s) if c=='1'))


def select(words,s):
    mask,value=pattern(s)
    return {x for x in words if x&mask==value}


@lru_cache(maxsize=300)
def truth(n,clauses):
    require(1<=n<=12,'unsupported dimension')
    for c in clauses:
        require(len(c)<=3 and len(set(map(abs,c)))==len(c) and
                all(type(v)==int and 1<=abs(v)<=n for v in c),'invalid test row')
    # Direct truth tables only. Never trust learned clauses or solver model counts.
    return frozenset(x for x in range(2**n)
        if all(any(bool(x & (1<<(abs(lit)-1)))==(lit>0) for lit in c) for c in clauses))


def transform(x,leaf):
    indices=leaf['change']
    mask=sum(1<<(i-1) for i in indices)
    if leaf['kind']=='flip':
        return x^mask
    values=sum(1<<(i-1) for i,c in zip(indices,leaf['values'],strict=True) if c=='1')
    return (x & ~mask)|values


def check_run(r):
    n,rows=r['n'],r['clauses']
    models=truth(n,tuple(tuple(c) for c in rows))
    live=set(models)
    require(r['status']==('SAT' if live else 'UNSAT'),'wrong decision')
    key=r['key']
    if models:
        require(len(key)==n and set(key)<=set('01') and int(key[::-1],2) in models,'wrong model')
    else:
        require(key is None,'unexpected key')
    work=r['work']
    attempts=r['attempts']
    counts=Counter(a['kind'] for a in attempts if a['outcome']=='accepted')
    for name,field in zip(KINDS,['single_repairs','overwrite_repairs','flip_repairs','guarded_repairs']):
        require(counts[name]==work[field],'repair counter '+name)
    require(counts['overwrite']+counts['flip']==work['block_repairs'],'block counter')
    require(sum(a['proof_checks'] for a in attempts)==work['proof_checks'],'proof counter')
    previous='*'*n
    budget=32
    log=[]
    images=[]
    guard_rows=[]
    header=dict(panel=r['panel'],id=r['id'],engine=r['engine'])
    for seq,a in enumerate(attempts,1):
        prefix=dict(**header,step=seq)
        pre=a['before']
        require(len(pre)==n and set(pre)<=set('01*'),'state width')
        require(all(x=='*' or x==y for x,y in zip(previous,pre)),'lost commitments')
        require(select(models,pre)==live,'pre-state model set')
        require(a['budget']==budget and budget-a['proof_checks']==a['remaining']>=0,'check budget')
        budget=a['remaining']
        i,v=a['target'],a['value']
        require(1<=i<=n and pre[i-1]=='*' and v in (0,1),'invalid target')
        wanted={x for x in live if ((x>>(i-1))&1)==v}
        source=live-wanted
        if a['source'] is not None:
            require(select(models,a['source'])==source,'wrong source state')
            require(select(models,a['destination'])==wanted,'wrong destination state')
        kept=live
        outcome=a['outcome']
        removed=set()
        if outcome=='accepted':
            k=a['kind']
            require(k in KINDS and a['code']==1+KINDS.index(k),'repair code')
            after=a['after']
            require(after==a['observed_end']==a['destination'],'incorrect commit')
            require(after[i-1]==str(v) and all(z=='*' or z==y for z,y in zip(pre,after)),'lost fixed bit')
            kept=select(models,after)
            require(kept==wanted and bool(kept)==bool(live),'decision or retained set changed')
            removed=live-kept
            require(removed==source,'wrong discarded set')
            leaves=a['leaves']
            require(leaves==[{k:v for k,v in t.items() if k!='passed'} for t in a['tests'] if t['passed']],
                    'leaf log differs from passed tests')
            require((k=='guarded')==bool(a['guards']),'missing guard records')
            if k!='guarded':
                require(len(leaves)==1 and leaves[0]['kind']==k,'unexpected leaf')
            # Record both sides of each tested guard in the true discarded-model population.
            for idx,g in enumerate(a['guards'],1):
                subset=select(models,g['domain'])
                require(subset<=removed and g['domain'][g['index']-1]=='*','bad guard state')
                zero={x for x in subset if not (x & (1<<(g['index']-1)))}
                guard_rows.append(dict(**prefix,guard=idx,level=g['level'],domain=g['domain'],
                                      index=g['index'],zero=len(zero),one=len(subset-zero)))
            covered=set()
            for number,leaf in enumerate(leaves,1):
                change=leaf['change']
                require(i in change and len(set(change))==len(change)
                        and all(1<=j<=n and pre[j-1]=='*' for j in change),'bad leaf mask')
                require(leaf['kind'] in KINDS[:3],'bad leaf type')
                require(leaf['kind']!='single' or change==[i],'bad single mask')
                require(set(leaf['values'])<=set('01') and
                        len(leaf['values'])==(0 if leaf['kind']=='flip' else len(change)),'bad values')
                domain=select(models,leaf['domain'])
                require(domain<=removed and not covered.intersection(domain),'wrong leaf partition')
                covered.update(domain)
                for x in sorted(domain):
                    y=transform(x,leaf)
                    require(y in kept,'image fails original clauses or retained state')
                    guards=[g for g in a['guards'] if x in select({x},g['domain'])]
                    if k=='guarded':
                        require([g['level'] for g in guards]==list(range(1,1+len(guards))) and guards,
                                'guard route missing')
                    path=[]
                    for g in guards:
                        j=g['index']
                        require(j not in change and leaf['domain'][j-1]==bits(x,n)[j-1],'guard changed')
                        path.append('x%d=%s'%(j,bits(x,n)[j-1]))
                    images.append(dict(**prefix,kind=k,leaf=number,action=leaf['kind'],
                                      guards=' '.join(path),original=bits(x,n),image=bits(y,n)))
            require(covered==removed,'discarded model without a map')
            previous=after
        else:
            require(outcome in ['declined','witness'] and a['observed_end']==pre and
                    a['after'] is None and not a['leaves'] and a['kind'] is None,'unaccepted commit')
            require(seq==len(attempts),'attempt after exit')
            if outcome=='declined':
                require(work['splits']>=1,'no fallback split')
            else:
                require(key is not None and int(key[::-1],2) in live,'invalid captured model')
        log.append(dict(**prefix,outcome=outcome,kind=a['kind'] or '',target=i,value=v,
                        before=pre,end=a['observed_end'],models_before=len(live),
                        discarded=len(removed),models_after=len(kept),proof_checks=a['proof_checks'],
                        guards=len(a['guards']),leaves=len(a['leaves'])))
        live=kept
    require(not live or int(key[::-1],2) in live,'returned model outside final state')
    top=dict(**header,n=n,clauses=len(rows),models=len(models),status=r['status'],key=key or '',
             attempts=len(log),accepted=sum(counts.values()),images=len(images),splits=work['splits'])
    return top,log,images,guard_rows


def save_csv(dest,rows):
    with dest.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def review(folder):
    cases=json.loads((HERE/'cases.json').read_text())
    unique={x['id']:x for x in cases}
    require(len(unique)==len(cases),'duplicate fixture ID')
    records=json.loads((folder/'traces.json').read_text())
    plain=json.loads((folder/'plain.json').read_text())
    expected=[(e,x['id']) for e in ENGINES for x in cases]
    require([(r['engine'],r['id']) for r in records]==expected,'missing or reordered records')
    groups=[[],[],[],[]]
    for r,p in zip(records,plain,strict=True):
        ref=unique[r['id']]
        require(ref=={k:r[k] for k in ref},'unexpected fixture change')
        require(p=={k:v for k,v in r.items() if k!='attempts'},'observer parity')
        try:
            top,log,images,guards=check_run(r)
        except Exception as ex:
            raise ValueError((r['engine'],r['id'],str(ex))) from ex
        groups[0].append(top)
        for g,rows in zip(groups[1:],[log,images,guards]):
            g.extend(rows)
    runs,log,images,guards=groups
    for name,group in zip(['runs','attempts','images','guards'],groups):
        save_csv(folder/(name+'.csv'),group)
    report=[]
    for e in (*ENGINES,'Total'):
        rows=[a for a in log if e=='Total' or a['engine']==e]
        part=[r for r in runs if e=='Total' or r['engine']==e]
        accepted=[a for a in rows if a['outcome']=='accepted']
        counts=Counter(a['kind'] for a in accepted)
        nonempty=[a for a in accepted if a['discarded']]
        require(set(r['kind'] for r in nonempty)==set(KINDS),'missing nonvacuous path')
        report.append(dict(engine=e,runs=len(part),attempts=len(rows),accepted=len(accepted),
                **{k:counts[k] for k in KINDS},declined=sum(a['outcome']=='declined' for a in rows),
                witness=sum(a['outcome']=='witness' for a in rows),nonempty=len(nonempty),
                one_sided=sum(a['models_before']>0 and a['discarded']==0 for a in accepted),
                unsat=sum(a['models_before']==0 for a in accepted),
                images=sum(a['discarded'] for a in accepted)))
    save_csv(folder/'summary.csv',report)
    print((folder/'summary.csv').read_text(),end='')
    require(report[-1]['images']==len(images),'image total')
    print('PASS: paired outputs, status, model sets, counters, commitments and all images')


if __name__=='__main__':
    review(Path(sys.argv[1]))
