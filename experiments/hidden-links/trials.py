"""Reproduce the paired sample and check each prediction by independent counting."""
import csv, json, hashlib
from collections import Counter
from links import HERE,solve
from design import samples
from audit import exact,audit
from condition import split

def run(out):
    with (HERE/'instances'/'reference.csv').open() as src:
        ref=list(csv.DictReader(src))
    assert len(ref)==1500
    summary={}
    with (out/'trials.csv').open('w',newline='') as target:
        for old,(seed,n,i,f) in zip(ref,samples(),strict=True):
            sha=hashlib.sha256(repr(f).encode()).hexdigest()
            assert (str(n),str(i),sha)==(old['n'],old['id'],old['sha256'])
            ground=exact(n,f)
            num,fixed,pairs=ground
            assert int(old['solutions'])==num
            row=dict(seed=seed,n=n,id=i,sha256=sha,solutions=num,true_units=len(fixed),true_pairs=len(pairs))
            stats=summary.setdefault(n,Counter())
            stats['sat']+=int(bool(num))
            stats['unsat']+=int(not num)
            stats['true_pairs']+=len(pairs)
            stats['true_units']+=len(fixed)
            stats['has_pairs']+=int(bool(pairs))
            # Executing one sweep separately also tests the specified stopping rule.
            first=solve(n,f,rounds=1,proof=True)
            final=solve(n,f,proof=True) if first['status']=='UNKNOWN' and first['added'] else first
            with_split=split(n,f,prior=final)
            row['pivot']=with_split.get('pivot')
            for name,a in [('one',first),('closure',final),('split',with_split)]:
                recovered=audit(n,f,a,ground)
                units=(a['forced'] or 0) if num else 0
                for key in ('status','rounds','tests','added','key'):
                    row[name+'_'+key]=a.get(key)
                row[name+'_units']=units
                row[name+'_pairs']=recovered
                stats[name+'_'+a['status']]+=1
                stats[name+'_units']+=units
                stats[name+'_pairs']+=recovered
                stats[name+'_has_pair']+=int(bool(recovered))
                stats[name+'_all_pairs']+=int(bool(pairs) and recovered==len(pairs))
                if name!='split':
                    stats[name+'_adds_any']+=int(a['added']>0)
            if n==4 and i==1:
                writer=csv.DictWriter(target,fieldnames=list(row),lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
            if i==100:
                target.flush()
                print(n,stats['sat'],stats['one_SAT'],stats['one_UNSAT'],stats['closure_SAT'],
                      stats['closure_UNSAT'],stats['split_SAT'],stats['split_UNSAT'],
                      stats['split_pairs'],stats['true_pairs'],flush=True)
    (out/'trials.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary
if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without -O.')
    run(HERE/'results')
