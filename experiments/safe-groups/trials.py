"""Sample runs with a separate exact decision and witness check for every residual."""
import csv, json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from design import HERE, dataset
from safe_groups import reduce_lock,variables
from oracle import exact, audit
from boundary import reduce_all,lift
from safe_groups import verify
from parity import project

METHODS = (('pure',1,False), ('five',5,False), ('both',5,True))


def run(out):
    out.mkdir(parents=True,exist_ok=True)
    with (HERE/'instances'/'reference.csv').open() as rf:
        ref = {(int(r['n']),int(r['id'])):r for r in csv.DictReader(rf)}
    assert len(ref) == 1000
    totals = {}
    with (out/'sample.csv').open('w',newline='') as file:
        for seed,n,i,f in dataset():
            count, model = exact(f,range(1,n+1))
            digest = sha256(repr(f).encode()).hexdigest()
            if n <= 16:
                row = ref.pop((n,i))
                assert digest==row['sha256'] and count==int(row['solutions'])
            rec = dict(seed=seed,n=n,id=i,sha256=digest,solutions=count)
            stat = totals.setdefault(n,Counter())
            stat['sat'] += int(count>0)
            stat['unsat'] += int(count==0)
            cache = {tuple(f):(count,model)}
            for name,cap,allow in METHODS:
                result = reduce_lock(n,f,cap,allow)
                audit(n,f,result,cap,count,cache)
                removed = len(f)-len(result.rest)
                deferred = sum(step.kind=='defer' for step in result.steps)
                rec[name+'_removed'] = removed
                rec[name+'_left'] = len(variables(result.rest))
                rec[name+'_deferred'] = deferred
                rec[name+'_nodes'] = result.nodes
                stat[name+'_any'] += int(removed>0)
                stat[name+'_full'] += int(not result.rest)
                stat[name+'_deferrals'] += int(deferred>0)
                if name=='both':
                    assert rec['pure_removed']<=rec['five_removed']<=removed
                    stat['five_extra'] += int(rec['five_removed']>rec['pure_removed'])
                    stat['both_extra'] += int(removed>rec['five_removed'])
            tables,last = reduce_all(n,f,cap=5)
            extra = len(f)-len(last.rest)
            rec['tables'] = len(tables)
            rec['pipeline_removed'] = extra
            rec['pipeline_left'] = len(variables(last.rest))
            stat['pipeline_any'] += int(extra>0)
            stat['pipeline_full'] += int(not last.rest)
            stat['pipeline_more_than_pure'] += int(extra>rec['pure_removed'])
            stat['pipeline_tables'] += int(bool(tables))
            post = f
            for t in tables:
                post = [c for c in post if set(t.inside).isdisjoint(map(abs,c))]
            audit(n,post,last,5,count,cache)
            if count:
                answer=lift(tables,last.extend(cache[tuple(last.rest)][1]))
                assert verify(f,answer)
            proj=project(n,f)
            rec['xor_detected'] = proj.equations
            rec['xor_removed'] = len(proj.removed)
            stat['xor_accepted'] += int(bool(proj.removed))
            if proj.removed:
                tables,last = reduce_all(n,proj.rest,cap=5)
                post = proj.rest
                for t in tables:
                    post = [c for c in post if set(t.inside).isdisjoint(map(abs,c))]
                audit(n,post,last,5,count,cache)
                if count:
                    answer=proj.lift(lift(tables,last.extend(cache[tuple(last.rest)][1])))
                    assert verify(f,answer)
            new_removed=len(f)-len(last.rest)
            rec['all_removed'] = new_removed
            rec['all_left'] = len(variables(last.rest))
            stat['all_any'] += int(new_removed>0)
            stat['all_full'] += int(not last.rest)
            stat['all_extra'] += int(new_removed>rec['pure_removed'])
            if i==1 and n==4:
                writer = csv.DictWriter(file,fieldnames=list(rec),lineterminator='\n')
                writer.writeheader()
            writer.writerow(rec)
            if i==100:
                file.flush()
                print(n,dict(stat),flush=True)
    assert not ref
    with (out/'sample.json').open('w') as tf:
        tf.write(json.dumps(totals,indent=2)+'\n')
    return totals


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Remove -O and enable assertions.')
    run(HERE/'results')
