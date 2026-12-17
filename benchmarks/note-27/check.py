from run import cases,hashlib,json,csv,sys
from statistics import mean,median
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'results.csv')))
assert len(rows)==160
for i,(family,k,n,f,label) in enumerate(cases()):
    for flag,x in zip([i%2,1-i%2],rows[2*i:2*i+2]):
        assert (x['family'],int(x['size']),int(x['variables']),int(x['rewrite']))==(family,k,n,flag)
        assert x['sha256']==hashlib.sha256(json.dumps(f).encode()).hexdigest()
        assert x['expected']==label and x['result'] in (label,'timeout')
        assert int(x['cost_ns'])>0
        if x['result']=='timeout':assert int(x['cost_ns'])==2000000000
for fam in ('cycle','wheel'):
    costs=[]
    for mode in '01':
        group=[x for x in rows if x['family']==fam and x['rewrite']==mode]
        t=[int(x['cost_ns'])/1e6 for x in group]
        costs.append(mean(t))
        print(fam,mode,'completed',sum(x['result']!='timeout' for x in group),'mean ms',mean(t),'median ms',median(t))
    print('change %',100*(costs[1]/costs[0]-1))
