"""Deterministic aggregate tables and timing-log consistency checks."""
from instances import *
from statistics import median
from collections import Counter
def report(out):
    controls=list(reading(out/'controls.csv'))
    rows=[];by_n=[];index={}
    for source in ['existing','fresh']:
        sets=list(reading(out/(source+'-checked.csv')))
        for a in sets:index[a['seed'],a['mode']]=a
        scopes=[('cover',sets)]
        if source=='fresh':
            scopes[0]=('cover',sets+[a for a in controls if a['mode']=='mean3'])
            scopes.append(('decision',[a for a in controls if a['task']=='decision']))
        for task,raw in scopes:
            for n in ['all']+sorted({x['n'] for x in raw},key=int):
                g=[a for a in raw if n=='all' or a['n']==n]
                for mode in sorted({a['mode'] for a in g}):
                    a=[r for r in g if r['mode']==mode]
                    b={r['seed']:r for r in g if r['mode']=='signed3'}
                    assert len(a)==len(b)
                    win=[r for r in a if r['answer']!='OPEN']
                    both=[r for r in win if b[r['seed']]['answer']!='OPEN']
                    assert all(b[r['seed']]['answer']==r['answer'] for r in both)
                    row=dict(source=source,task=task,n=n,mode=mode,total=len(a),finished=len(win),SAT=sum(r['answer']=='SAT' for r in win),UNSAT=sum(r['answer']=='UNSAT' for r in win),OPEN=len(a)-len(win),nodes=sum(int(r['nodes']) for r in a),gained_by_signed3=sum(r['answer']=='OPEN' and b[r['seed']]['answer']!='OPEN' for r in a),lost_by_signed3=len(win)-len(both),both=len(both),signed3_smaller=sum(int(r['nodes'])>int(b[r['seed']]['nodes']) for r in both))
                    if n=='all':rows.append(row)
                    else:by_n.append(row)
    save(out/'summary.csv',rows);save(out/'by-size.csv',by_n)
    from study import fresh
    from algebra import rows as equations, rank
    images=[]
    for seed,n,f in fresh():
        a=index[str(seed),'signed3']; r=rank(u for u,b in equations(f))
        x=a['keys']; bits=(int(x)-1).bit_length() if x and int(x) else ''
        images.append(dict(seed=seed,n=n,rank=r,keys=x,minimum_key_index_bits=bits,distinct_patterns=x if r==n else '',cover_dimension=a['cover_dim']))
    save(out/'fresh-images.csv',images)
    # Match original timing runs to their exact deterministic counterparts.
    t=list(reading(DATA/'timings.csv'))
    assert json.loads((DATA/'machine.json').read_text())['source']==sha256((HOME/'branches.cpp').read_bytes()).hexdigest()
    summary=[]
    for family in ('same','permuted','fresh0','fresh1'):
        items={}
        for r in t:
            if r['family']!=family:continue
            items.setdefault(r['case'],{})[r['mode']]=r
            if family!='permuted':
                z=index[r['case'] if family.startswith('fresh') else '17012809',r['mode']]
                assert all(r[k]==z[j] for k,j in zip('sha256 complete nodes scan extra pairs leaves'.split(),'sha256 complete nodes row_scans extra_scans pair_checks leaves_visited'.split()))
        p=[(pair['count'],pair['signed3']) for pair in items.values()]
        assert all(a['position']!=b['position'] and a['sha256']==b['sha256'] for a,b in p)
        q=[(a,b) for a,b in p if a['complete']==b['complete']=='1']
        def times(i):return [int(r[i]['ns'])/1e6 for r in q]
        summary.append(dict(family=family,pairs=len(p),both=len(q),faster_when_both=sum(int(a['ns'])>int(b['ns']) for a,b in q),
                count_median_ms=round(median(times(0)),5),signed3_median_ms=round(median(times(1)),5),ratio_median=round(median(int(a['ns'])/int(b['ns']) for a,b in q),6),
                count_total_ms=round(sum(int(a['ns']) for a,b in p)/1e6,3),signed3_total_ms=round(sum(int(b['ns']) for a,b in p)/1e6,3)))
    save(out/'paired-times.csv',summary)
if __name__=='__main__':
    import sys
    report(Path(sys.argv[1]))
