"""Recreate each input and check raw keys, support reports and certificate pairs."""
from data import *
from panels import jobs,generate
from verify import valid
from families import serialize
from collections import Counter
def run(dest):
    walks=unpack(dest/'walk.json.gz');subs=unpack(dest/'ablation.json.gz')
    ws={d['seed']:d for d in csv.DictReader((dest/'walk.csv').open())}
    ab={d['seed']:d for d in csv.DictReader((dest/'ablation.csv').open())}
    msg=[];total=Counter();examples=[]
    for group in ('prior','new','small','large','density'):
        w=unpack(dest/(group+'.json.gz'))
        panel={d['seed']:d for d in csv.DictReader((dest/(group+'.csv')).open())}
        labels=Counter()
        for case in jobs(group):
            g,n,k,s=case
            F,ops=generate(case)
            r=panel[str(s)];c=w[str(s)]
            assert digest(n,F)==r['sha256']==ws[str(s)]['sha256']
            assert r['answer']==c['status'] and r['route']==c['route']
            keys={j:c[j] for j in ('current','previous','reference')}
            keys['walk']=walks[str(s)]
            assert bool(keys['walk'])==bool(int(ws[str(s)]['success']))
            for v,tag in [('current','answer'),('previous','old'),('reference','ref')]:
                assert bool(keys[v])==(r[tag]=='SAT')
            if g=='new':
                keys.update({'ablation_'+p:q for p,q in subs[str(s)].items()})
                for name,word in subs[str(s)].items():assert bool(word)==(ab[str(s)][name]!='unresolved')
            for name,word in keys.items():
                if not word:continue
                assert len(word)==n and set(word)<={'0','1'} and valid(F,list(map(int,word)))
                labels[name]+=1
            for idx,u,v in c['links']:
                assert u!=v and u in F[idx] and v in F[idx] and c['current'][u]!=c['current'][v]
            if g=='prior' and r['old']=='OPEN' and r['answer']=='SAT' and not examples:
                (dest/'earlier-miss.nae').write_bytes(serialize(n,F));examples.append(str(s))
        total.update(labels)
        msg.append(f'{g} ({len(panel)}) '+str(dict(labels)))
    msg.append('Earlier example seed '+examples[0])
    msg.append('Checked stored witnesses, including repeated cases across methods, '+str(sum(total.values())))
    print(*msg,sep='\n')
    (dest/'audit.txt').write_text('\n'.join(msg)+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))
