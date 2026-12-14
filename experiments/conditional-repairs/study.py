"""Reproduce the conditional repair study without modifying a Note 07 checkout."""
import argparse, csv, json, shutil, sys, subprocess, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from collections import Counter
from conditional import next_step

def start(folder):
    sys.path.insert(0,str(folder))

def extend(c,trace):
    return dict(c,prefix=c['prefix']+[t[2] for t in trace if t[2]])

def benchmark(c):
    from instances import uid, residual, check_key
    from kernel import Kernel
    from pair_search import try_pairs
    from probe import resume
    pre=resume(c,'repair',2)
    rec=dict(case=uid(c), base=pre['status'], base_calls=pre['calls'],
             base_key=pre['key'], base_trace=pre['trace'])
    if pre['status']!='UNKNOWN':
        return rec
    cur=extend(c,pre['trace'])
    f=residual(cur)
    trial=try_pairs(cur)
    comparison=resume(cur,'direct',cur['n'])
    fixed,control=next_step(Kernel(f), fixed=True)
    rec.update(pair=trial, direct=comparison, fixed=fixed, control=control, rounds=[])
    while True:
        step,stats=next_step(Kernel(residual(cur)))
        item=dict(cert=step, statistics=stats)
        rec['rounds'].append(item)
        if step is None:
            rec.update(status='UNKNOWN',key=None)
            break
        cur=dict(cur,prefix=cur['prefix']+[[step['target']]])
        base=resume(cur,'repair',2)
        item['after']=base
        cur=extend(cur,base['trace'])
        if base['status']!='UNKNOWN':
            rec.update(status=base['status'], key=base['key'])
            break
    for result in [rec,trial,comparison]:
        if result['status']=='SAT':
            assert len(result['key'])==c['n'] and check_key(result['key'],c['rows'])
    return rec

def verify_cert(f,cert,check_control=False):
    """Independent universal check over disjoint cubes of all solutions.
    Each image cube must contain a true fixed literal in every clause.
    Check the implementation's P2 blocks with the portable reference too.
    """
    from exact import masks,cubes
    from instances import simplify
    from reference import Propagator
    from probe import tails
    t,g=cert['target'],cert['guard']
    active=sorted({abs(l) for c in f for l in c})
    assert abs(t)!=g and abs(t) in active and g in active
    rules=list(map(masks,f))
    p2=Propagator(f)
    counts=[0,0]
    keep=total=0
    blocks=[]
    for signed,block in zip((-g,g),cert['blocks'],strict=True):
        w=set(block)
        assert w == p2.close([t] if check_control else [t,signed])
        assert t in w and simplify(f,w)
        for _,d in tails(f,w):
            assert p2.close([-t,signed]+[-u for u in d]) is None
        blocks.append(masks(w))
    # Tests whether the unconditional P2(t) block also worked for all keys.
    single=masks(p2.close([t]))
    bit=1<<(abs(t)-1)
    gate=1<<(g-1)
    def holds(p,q,block):
        pos,neg=block
        pp=(p & ~neg)|pos
        qq=(q & ~pos)|neg
        return all(pp&a or qq&b for a,b in rules)
    simple=True
    for p,q in cubes(f):
        assert all(p&a or q&b for a,b in rules)
        total+=1<<(len(active)-(p|q).bit_count())
        if simple and not holds(p,q,single):
            simple=False
        if not (q if t>0 else p)&bit:
            keep+=1<<(len(active)-(p|q|bit).bit_count())
        if (p if t>0 else q)&bit: continue
        p0,q0=(p,q|bit) if t>0 else (p|bit,q)
        for sign,block in enumerate(blocks):
            if (q0 if sign else p0)&gate: continue
            pt,qt=(p0|gate,q0) if sign else (p0,q0|gate)
            counts[sign]+=1<<(len(active)-(pt|qt).bit_count())
            assert holds(pt,qt,block)
    assert sum(counts)+keep==total
    assert (not total) or keep
    return dict(active_keys=total,active_survivors=keep,changed_by_guard=counts,
                simple_block_valid=simple)

def audit(spec):
    """Run only after all proposals have finished. No audit feedback."""
    from instances import residual, uid
    c,r=spec
    assert uid(c)==r['case']
    if r['base']!='UNKNOWN': return r
    cur=extend(c,r['base_trace'])
    if r['fixed']:
        r['fixed_audit']=verify_cert(residual(cur),r['fixed'],True)
    for row in r['rounds']:
        step=row['cert']
        if not step: break
        row['audit']=verify_cert(residual(cur),step)
        cur=dict(cur,prefix=cur['prefix']+[[step['target']]])
        cur=extend(cur,row['after']['trace'])
    return r

def summarize(data,out):
    stalled=[r for r in data if r['base']=='UNKNOWN']
    rows=[]
    for r in stalled:
        first=r['rounds'][0]
        accepted=[p for p in r['rounds'] if p['cert']]
        a=first.get('audit',{})
        rows.append(dict(case=r['case'],fixed=int(bool(r['fixed'])),certified=int(bool(accepted)),
                    target=first['cert']['target'] if accepted else '',
                    guard=first['cert']['guard'] if accepted else '',
                    before_any_key=int(bool(accepted) and not first['statistics'].get('first_hit')),
                    first_probe_hit=first['statistics'].get('first_hit',''),
                    simple_valid=a.get('simple_block_valid',''),active_keys=a.get('active_keys',''),
                    survivors=a.get('active_survivors',''),
                    first_calls=first['statistics']['calls'],moves=len(accepted),
                    conditional_calls=sum(p['statistics']['calls']+p.get('after',{}).get('calls',0)
                                          for p in r['rounds']),
                    result=r['status'],key=r['key'] or '',pairs=r['pair']['status'],
                    pair_calls=r['pair']['trials'],direct=r['direct']['status'],
                    direct_calls=r['direct']['calls']))
    with (out/'results.csv').open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    def count(records):
        amounts={k:sum(r[k] for r in records) for k in ('fixed','certified','before_any_key','moves','first_calls','conditional_calls','pair_calls','direct_calls')}
        return dict(cases=len(records),**amounts,
                    old_block_fails=sum(r['simple_valid'] is False for r in records),
                    completed=sum(r['result']=='SAT' for r in records),
                    unknown=sum(r['result']=='UNKNOWN' for r in records),
                    pair_keys=sum(r['pairs']=='SAT' for r in records),
                    direct_keys=sum(r['direct']=='SAT' for r in records))
    summary=dict(base=dict(Counter(r['base'] for r in data)),all_stalls=count(rows),
                 previously_selected=count([r for r in rows if r['case'].startswith('selected')]),
                 previously_fresh=count([r for r in rows if r['case'].startswith('fresh')]))
    text=json.dumps(summary,indent=2,sort_keys=True)
    (out/'summary.json').write_text(text+'\n')
    print(text)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--out',type=Path,default=Path('rerun'))
    ap.add_argument('--native',action='store_true')
    args=ap.parse_args()
    if not __debug__ or args.workers<1: ap.error('Use assertions and a positive worker count.')
    source=args.repo.resolve()/'experiments'/'proof-gaps'
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        modules=['instances.py','kernel.py','reference.py','probe.py','exact.py','pair_search.py','fast.cpp','inputs/stalls.jsonl']
        for name in modules:
            dest=tmp/name
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(source/name,dest)
        stamp={name:hashlib.sha256((tmp/name).read_bytes()).hexdigest() for name in modules}
        (out/'inputs.json').write_text(json.dumps(stamp,sort_keys=True,indent=2)+'\n')
        if args.native:
            if not sys.platform.startswith('linux'): ap.error('Use Linux/WSL with c++ for --native.')
            subprocess.run(['c++','-std=c++17','-O3','-fPIC','-shared',str(tmp/'fast.cpp'),'-o',str(tmp/'fast.so')],check=True)
        start(tmp)
        from instances import inputs
        cases=list(inputs())
        from compare import investigate,audit_trigger,finish
        with ProcessPoolExecutor(args.workers,initializer=start,initargs=(tmp,)) as pool:
            data=list(pool.map(benchmark,cases))
            trigger=list(pool.map(investigate,cases))
            print('Finished the solver runs. Starting independent certificate checks.',flush=True)
            checked=list(pool.map(audit,zip(cases,data,strict=True)))
            tested=list(pool.map(audit_trigger,((c,r,q) for c,r,q in zip(cases,data,trigger,strict=True) if q is not None)))
        finish(out,checked,tested)
        with (out/'certificates.jsonl').open('w') as file:
            for rec in checked:
                print(json.dumps(rec,sort_keys=True,separators=(',',':')),file=file)
        summarize(checked,out)

if __name__=='__main__': main()
