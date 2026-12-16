"""Note 22. SAT witnesses only. An unsuccessful sufficient test returns OPEN."""
from screen import transform,improve
from residual import Parity,simplify,sparse,components,cover,complete,expand
import json,sys
from pathlib import Path
from algebra import validate

def pairs(n,F,b,wild):
    P=Parity(n);links=[]
    for i,t in enumerate(F):
        if b['used'][i]:
            u,v=[v+1 for v in t if b['colors'][v]!=wild[b['owner'][v]]]
            if not P.oppose(u,v):raise ValueError('Invalid local coloring')
            links.append((i,u-1,v-1))
    return [P.find(i+1) for i in range(n)],links

def evaluate(n,F,mapping,allow_sparse=True):
    P,rows,steps,info=simplify(n,F,mapping)
    info.update(forest=None,dense=None,q=None,tries=0,binary=0)
    if rows is None:return None,info
    r,ps=sparse(rows) if allow_sparse else (rows,[])
    cs=[(part,cover(part)) for part in components(r)]
    info.update(forest=len(ps),dense=len(r),q=max([len(h) for c,h in cs] or [0]))
    return (P,steps+ps,cs),info

def finish(n,F,mapping,state,info,limit=None):
    if state is None:return None,'parity conflict'
    P,steps,cs=state
    if limit==None:limit=(96*len(F)).bit_length()-1
    if info['q']>limit:return None,'cover cap'
    vals={}
    for c,h in cs:
        z,t,b=complete(c,h);info['tries']+=t;info['binary']+=b
        if z is None:return None,'empty restriction'
        vals.update(z)
    answer=expand(F,mapping,P,steps,vals)
    return answer,('cover' if cs else 'matching' if info['forest'] else 'leaf' if info['leaves'] else 'parity')

def solve(n,F,threshold=2,refine=True,seal_modes=(False,True),rotations=3,allow_sparse=True,forced=None):
    validate(n,F)
    attempts=[];pool=[]
    for seal in seal_modes:
        a,b=transform(n,F,threshold,seal,forced=forced)
        bits=b['wild']
        for p in range(rotations):
            b['wild']=[(c+p)%3 for c in bits]
            w,moves=improve(n,F,b) if refine else (b['wild'],0)
            m,links=pairs(n,F,b,w)
            state,k=evaluate(n,F,m,allow_sparse)
            log=dict(seal=seal,rotation=p,moves=moves,**a,**k)
            attempts.append(log)
            if state is None:continue
            pool.append((k['q'],k['dense'],len(attempts)-1,state,m,links))
            if not k['q']:break
        if pool and pool[-1][0]==0:break
    for q,size,j,state,m,links in sorted(pool):
        x,path=finish(n,F,m,state,attempts[j])
        attempts[j]['route']=path
        if x is not None:
            return x,dict(status='SAT',route=path,choice=j,attempts=attempts,links=links)
    return None,dict(status='OPEN',route='unresolved',choice=None,attempts=attempts,links=[])

def read(path):
    rows=[tuple(map(int,line.split())) for line in Path(path).read_text().splitlines() if line.strip()]
    n,m=rows.pop(0)
    if m!=len(rows):raise ValueError('Row count')
    validate(n,rows)
    return n,rows

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Keep assertions enabled')
    n,F=read(sys.argv[1]);x,a=solve(n,F)
    print(a['status'],a['route'],'on',n,'variables and',len(F),'rows')
    if x is not None:
        print('Selected pass',a['attempts'][a['choice']])
        print('Checked key',''.join(map(str,x)) if n<=120 else 'available in optional JSON output')
    if len(sys.argv)>2:
        with open(sys.argv[2],'x') as fp:json.dump(dict(key=x,**a),fp)

