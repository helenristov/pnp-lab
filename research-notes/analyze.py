import csv,glob,statistics as st,collections as co,json
from pathlib import Path
modes=['Wide','Fast','MiniSat22','Glucose42']
manifest={r['id']:r for r in csv.DictReader(open('manifest.csv'))}
d=co.defaultdict(list)
for path in sorted(glob.glob('worker*.csv')):
 for r in csv.DictReader(open(path)):
    k=r['id']
    assert r['group']==manifest[k]['family'] and r['label']==manifest[k]['label']
    assert r['status'] in [r['label'],'timeout'],r
    assert int(r['ns'])>0
    d[k,r['mode']].append(r)
assert len(d)==208*4
for k in manifest:
 for m in modes:assert sorted(r['rep'] for r in d[k,m])==list('012')
def done(k,m):return all(r['status']!='timeout' for r in d[k,m])
def cost(k,m):return st.mean(int(r['ns'])/1e6 for r in d[k,m])
def splits(k,m):
 z={int(r['splits']) for r in d[k,m]};assert len(z)==1
 return z.pop()
raw=['CBS','RTI','BMS','Random150','Random200','Random250','Color','Matching','Tseitin','Sparse']
groups={'All':raw,'SATLIB':raw[:3],'CNFgen':raw[3:],'Random':raw[3:6],**{g:[g] for g in raw},'SAT':raw,'UNSAT':raw}
with open('summary.csv','w') as fp,open('paired.csv','w') as fh:
 w=csv.writer(fp);w.writerow('family solver n completed timeout_calls mean_penalty shared shared_mean shared_median fastest_shared'.split())
 v=csv.writer(fh);v.writerow('family shared gained lost faster slower reduced equal increased NativePlusSplits NativeSplits'.split())
 for g,ls in groups.items():
    ids=[k for k,r in manifest.items() if r['family'] in ls and (g not in ['SAT','UNSAT'] or r['label']==g)]
    joint=[k for k in ids if all(done(k,m) for m in modes)]
    print(g,len(ids),len(joint),end=' ')
    for m in modes:
        score=st.mean(cost(k,m) for k in ids)
        solved=sum(done(k,m) for k in ids)
        shared=[cost(k,m) for k in joint]
        wins=sum(cost(k,m)==min(cost(k,x) for x in modes) for k in joint)
        w.writerow([g,m,len(ids),solved,sum(r['status']=='timeout' for k in ids for r in d[k,m]),score,len(joint),st.mean(shared) if shared else '',st.median(shared) if shared else '',wins])
        print(f'{solved}/{score:.2f}',end=' ')
    a,b=modes[:2]
    both=[k for k in ids if done(k,a) and done(k,b)]
    diff=[splits(k,a)-splits(k,b) for k in both]
    v.writerow([g,len(both),sum(done(k,a) and not done(k,b) for k in ids),sum(done(k,b) and not done(k,a) for k in ids),sum(cost(k,a)<cost(k,b) for k in both),sum(cost(k,a)>cost(k,b) for k in both),sum(x<0 for x in diff),diff.count(0),sum(x>0 for x in diff),sum(splits(k,a) for k in both),sum(splits(k,b) for k in both)])
    print()
print('timeout calls',sum(r['status']=='timeout' for v in d.values() for r in v))
print('partial',[(k,m) for (k,m),rs in d.items() if len({r['status'] for r in rs})>1])
with open('per_input.csv','w') as fp:
 w=csv.writer(fp);w.writerow(['id','label']+modes)
 for k in manifest:w.writerow([k,manifest[k]['label']]+[cost(k,m) if done(k,m) else 'timeout' for m in modes])
