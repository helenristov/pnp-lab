"""Join clause-only runs to verified audit records, replay two target orders
and export per-formula counts. There is no enumeration of solution sets.
"""
import csv,json
from collections import Counter
from locks import ROOT,formulas,size,read,literals,threats

MODES=('local8','local9','global8','global9')

def depth(tree):
    it=iter(tree)
    def visit():
        return 0 if next(it)==0 else 1+max(visit(),visit())
    d=visit()
    assert next(it,None) is None
    return d

def analyze(group,name,f,a,e,s):
    two={t for t,k,ds,w in a['passing']}
    forced=set(a['forced'])
    repairs=dict(e.get('repairs',[]))
    costs={t:max([depth(tr) for _,tr in trees] or [0])for t,trees in repairs.items()}
    costs_min=min(costs.values(),default=None)
    degree=Counter(v for c in f for v in c)
    nums=literals(size(name))
    few=sorted(nums,key=lambda t:degree[-t])
    pairs=min((len(ds) for t,k,ds,w in a['passing']),default=None)
    opp=min((k for t,k,ds,w in a['passing']),default=None)
    shape=('unsolvable' if not a['sat'] else 'none' if not two else
           'pure' if opp==0 else 'forced_support' if pairs==0 else 'pair_needed')
    row=dict(name=name,batch=group,dials=size(name),clauses=len(f),solvable=int(a['sat']),
             forced_dials=len(forced),two_sided_turns=len(two),structure=shape,
             min_opposed=opp,min_paired_clauses=pairs,global_best_depth=costs_min)
    for m in MODES:
        counts=s[m]
        proofs=dict(counts['proofs'])
        assert len(counts['hit_counts'])==len(nums)
        events=dict(zip(nums,counts['hit_counts']))
        live=two & set(proofs)
        row[m+'_count']=len(live)
        row[m+'_nodes']=counts['nodes']
        row[m+'_scores']=counts['scores']
        row[m+'_events']=sum(counts['hit_counts'])
        if m.startswith('global'):
            assert live=={t for t,d in costs.items() if d<=int(m[-1])}
        for order_name,order in [('id',nums),('few',few)]:
            label=m+'_'+order_name
            first=next((t for t in order if t in proofs),None)
            pos=len(order) if first is None else order.index(first)
            pre=sum(events[t] for t in order[:pos])
            kind=('unknown' if first is None else 'vacuous' if not a['sat'] else
                  'two_sided' if first in two else 'forced')
            if kind=='forced':assert first in forced
            if first is not None:assert events[first]==0
            row[label+'_first']=first
            row[label+'_kind']=kind
            row[label+'_before']=pre if first is not None else None
    row['earlier_miss']=int(bool(two) and not row['local8_count'])
    row['first_verified_global9']=next((t for t in nums if t in two and costs[t]<=9),None)
    row['best_depth_target']=min(two,key=lambda t:(costs[t],abs(t),t)) if two else None
    example=next((v for v in a['passing'] if v[0]==row['first_verified_global9']),None)
    if example:
        t,k,ds,w=example
        row['support_of_example']='pure' if k==0 else 'pair_needed' if ds else 'forced_support'
        row['example_opposed_clauses']=' '.join(str(j) for j,_ in threats(f,t))
        row['example_paired_clauses']=' '.join(map(str,ds))
    else:
        row['support_of_example']=row['example_opposed_clauses']=row['example_paired_clauses']=''
    return row

def summarize(rows):
    r=dict(total=len(rows),sat=sum(x['solvable'] for x in rows),
           eligible=sum(bool(x['two_sided_turns'])for x in rows),
           structure=dict(Counter(x['structure'] for x in rows)),
           num_paired=dict(Counter(str(x['min_paired_clauses']) for x in rows if x['two_sided_turns'])),
           depth_hist=dict(Counter(str(x['global_best_depth']) for x in rows if x['two_sided_turns'])),
           failures=[x['name'] for x in rows if x['two_sided_turns'] and not x['global9_count']])
    for m in MODES:
        z=dict(covered=sum(bool(x[m+'_count']) for x in rows),
               nodes=sum(x[m+'_nodes'] for x in rows),scores=sum(x[m+'_scores'] for x in rows),
               complete_events=sum(x[m+'_events'] for x in rows))
        for order in ('id','few'):
            lab=m+'_'+order
            z[order]=dict(first=dict(Counter(x[lab+'_kind'] for x in rows)),
                          before_any_key=dict(Counter(x[lab+'_kind'] for x in rows if x[lab+'_before']==0)))
        r[m]=z
    return r

def save_csv(path,rows,fields):
    with path.open('w',newline='',encoding='utf-8') as out:
        w=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def run(folder=ROOT/'data',dest=ROOT/'data'):
    old=read(ROOT/'inputs/note10.jsonl')
    result={}
    allrows=[]
    for group in ['original','holdout','larger']:
        batch=[]
        inputs=[read(folder/(group+'-'+kind+'.jsonl')) for kind in ('audit','evidence','search')]
        for i,((name,f),a,e,s) in enumerate(zip(formulas(group),*inputs,strict=True)):
            assert name==a['name']==e['name']==s['name']
            row=analyze(group,name,f,a,e,s)
            if group=='original':
                prev=old[i]
                assert name==prev['name']
                assert (row['solvable']==bool(prev['models']) and
                        bool(row['two_sided_turns'])==bool(prev['hindsight'] and prev['hindsight'][0]==1))
                assert prev['proofs']==s['local8']['proofs']
                assert prev['trials']==row['local8_nodes']
                assert prev['complete_branches']==row['local8_events']
                assert set(prev['live'])=={t for t,*_ in a['passing']} & set(dict(prev['proofs']))
                assert prev['solutions_seen']==row['local8_id_before']
            batch.append(row)
        allrows.extend(batch)
        result[group]=summarize(batch)
        result[group+'_misses']=summarize([r for r in batch if r['earlier_miss']])
        result[group+'_successes']=summarize([r for r in batch if r['local8_count']])
    misses=[x for x in allrows if x['batch']=='original' and x['earlier_miss']]
    assert len(misses)==130
    dest.mkdir(parents=True,exist_ok=True)
    save_csv(dest/'cases.csv',allrows,allrows[0].keys())
    fields=['name','structure','min_paired_clauses','forced_dials','two_sided_turns',
        'local9_count','global8_count','global9_count','global_best_depth',
        'first_verified_global9','support_of_example','example_opposed_clauses',
        'example_paired_clauses','global9_id_first','global9_id_kind','global9_id_before',
        'global9_few_first','global9_few_kind','global9_few_before']
    save_csv(dest/'missed-130.csv',misses,fields)
    (dest/'summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    results=run(ROOT/'data',ROOT/'rerun')
    print(json.dumps(results['original_misses'],indent=2))
