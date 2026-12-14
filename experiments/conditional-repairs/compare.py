"""Evaluate and audit the one-helper repair from identical saved stopping points."""
import json
from trigger import repair
from study import extend
from conditional import affected
from itertools import product

def investigate(c):
    import probe
    from instances import residual,uid,check_key
    from kernel import Kernel
    class Tracking(Kernel):
        hits=0
        def call(self,a=(),need_block=True):
            v,w=super().call(a,need_block)
            if v==0: Tracking.hits+=1
            return v,w
    # Also count full solutions in the standard proof routine, which can
    # deliberately ignore a complete assignment inside a failed refutation.
    probe.Kernel=Tracking
    try:
        base=probe.resume(c,'repair',2)
    finally:
        probe.Kernel=Kernel
    if base['status']!='UNKNOWN':return None
    cur=extend(c,base['trace'])
    rounds=[]
    while True:
        f=residual(cur)
        step,info=repair(Kernel(f))
        item=dict(step=step,info=info)
        rounds.append(item)
        if step is None: break
        cur=dict(cur,prefix=cur['prefix']+[[step['target']]])
        base=probe.resume(cur,'repair',2)
        item['after']=base
        cur=extend(cur,base['trace'])
        if base['status']!='UNKNOWN':break
    if base['status']=='SAT':
        assert check_key(base['key'],c['rows'])
    return dict(case=uid(c),rounds=rounds,status=base['status'],prior_full_hits=Tracking.hits,
                key=base['key'])

def check_step(f,step,inspect=False):
    """Independent reference P2 checks followed by an exact, disjoint cube audit."""
    from reference import Propagator
    from exact import cubes,masks
    p=Propagator(f)
    t=step['target']
    required=[list(u for u in c if u!=-t) for c in f if -t in c]
    assert [d for d,_ in step['rules']]==required
    obligations=[]
    for d,u in step['rules']:
        a=[-t]+[-q for q in d]
        if not u:
            assert p.close(a) is None
            continue
        assert u in d
        for tail in affected(f,{t,u}):
            query=a+[-q for q in tail]
            assert p.close(query) is None
            obligations.append(query)
    n=len(p.active)
    indexed=list(map(masks,f))
    def fix(P,Q,bits):
        i,j=masks(bits)
        if P&j or Q&i:return None
        return P|i,Q|j
    def count(P,Q):
        return 1<<(n-(P|Q).bit_count())
    def holds(P,Q,bits):
        i,j=masks(bits)
        pp,qq=(P&~j)|i,(Q&~i)|j
        return all(pp&x or qq&y for x,y in indexed)
    total=kept=0
    triggers=[0]*len(step['rules'])
    bad_fixed=False
    for P,Q in cubes(f):
        total+=count(P,Q)
        keep=fix(P,Q,[t])
        if keep:kept+=count(*keep)
        if not holds(P,Q,[t]):bad_fixed=True
        for j,(d,u) in enumerate(step['rules']):
            part=fix(P,Q,[-t]+[-q for q in d])
            if part:
                triggers[j]+=count(*part)
                assert u and holds(*part,[t,u])
    # Outside this union no initially true clause can fail after t is set.
    assert not total or kept
    assert bool(sum(triggers))==bad_fixed
    out=dict(active_keys=total,survivors=kept,trigger_counts=triggers)
    if inspect:out['refutations']=obligations
    return out

def audit_trigger(spec):
    from instances import residual,uid
    c,r,q=spec
    assert uid(c)==r['case']==q['case']
    cur=extend(c,r['base_trace'])
    for i,item in enumerate(q['rounds']):
        step=item['step']
        if step:
            item['audit']=check_step(residual(cur),step,uid(c)=='selected-64-73' and not i)
            cur=dict(cur,prefix=cur['prefix']+[[step['target']]])
            cur=extend(cur,item['after']['trace'])
    return q

def finish(out,records,tests):
    import csv
    known={r['case']:r for r in records}
    rows=[]
    with (out/'triggered.jsonl').open('w') as fp:
        for q in tests:
            print(json.dumps(q,sort_keys=True,separators=(',',':')),file=fp)
            sub=q['rounds']
            s=sub[0]
            guard=known[q['case']]['rounds'][0]
            rows.append(dict(case=q['case'],prior_key_probes=q['prior_full_hits'],
                     guard_first=int(bool(guard['cert'])),guard_before_hit=int(bool(guard['cert']) and not guard['statistics'].get('first_hit')),
                     triggered_first=int(bool(s['step'])),triggered_before_hit=int(bool(s['step']) and not s['info']['first_hit']),
                     first_dial=s['step']['target'] if s['step'] else '',
                     active_keys=s.get('audit',{}).get('active_keys',''),survivors=s.get('audit',{}).get('survivors',''),
                     first_calls=s['info']['calls'],moves=sum(bool(a['step']) for a in sub),
                     calls=sum(a['info']['calls']+a.get('after',{}).get('calls',0) for a in sub),
                     result=q['status'],key=q['key'] or ''))
    with (out/'triggered.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    report={key:sum(r[key] for r in rows) for key in ('guard_first','guard_before_hit','triggered_first','triggered_before_hit','first_calls','moves','calls')}
    report.update(completed=sum(r['result']=='SAT' for r in rows),unknown=sum(r['result']=='UNKNOWN' for r in rows),
                  old_probes_saw_key=sum(bool(r['prior_key_probes']) for r in rows),
                  guard_before_both=sum(r['guard_before_hit'] and not r['prior_key_probes'] for r in rows),
                  triggered_before_both=sum(r['triggered_before_hit'] and not r['prior_key_probes'] for r in rows),
                  trigger_only=sum(r['triggered_first'] and not r['guard_first'] for r in rows),
                  guard_only=sum(not r['triggered_first'] and r['guard_first'] for r in rows))
    text=json.dumps(report,sort_keys=True,indent=2)
    (out/'trigger-summary.json').write_text(text+'\n')
    print(text)
