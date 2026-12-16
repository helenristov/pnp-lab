"""Find a small set of exceptional components, then solve the remaining Boolean links.
This procedure is exact for the finite list of local options, not for arbitrary NAE."""
from itertools import product
from math import prod

def split(grid):
    """A redundant table, an obstruction, or two nonempty classes at either end."""
    if all(all(row) for row in grid):return 'free'
    row=grid[0]
    if not any(row) or all(row):return 'bad'
    a=tuple(int(u[0]!=row[0]) for u in grid)
    b=tuple(int(v!=row[0]) for v in row)
    parity=1-int(row[0])
    if not any(a):return 'bad'
    if all(bool(grid[i][j])==(x^y==parity) for i,x in enumerate(a) for j,y in enumerate(b)):
        return a,b,parity
    return 'bad'

def pack_bad(m,tables):
    by=[[] for i in range(m)];obstacles=[];gone=set()
    for u,v,t in tables:
        r=split(t)
        if r=='free' or u in gone or v in gone:continue
        if r=='bad':
            obstacles.append([u,v]);gone.update([u,v])
        else:
            a,b,d=r
            by[u].append((v,a));by[v].append((u,b))
    for i in range(m):
        if i in gone:continue
        seen=None
        for v,label in by[i]:
            if v in gone:continue
            if seen is None:seen=(v,label)
            elif seen[1]!=label:
                w=[i,seen[0],v];gone.update(w);obstacles.append(w);break
    return sorted(gone),obstacles

def option_search(sizes,tables,limit):
    m=len(sizes);deleted,obstacles=pack_bad(m,tables)
    record=dict(deleted=deleted,obstructions=obstacles,trials=0,
                space=prod(sizes[i] for i in deleted),count=None,chosen=[])
    if not sizes or min(sizes)<1 or record['space']>limit:return record
    D=set(deleted);labels={};edges=[[] for i in range(m)]
    checks=[]
    for u,v,g in tables:
        if u in D or v in D:checks.append((u,v,g));continue
        eq=split(g)
        if eq=='free':continue
        assert eq!='bad'
        a,b,d=eq
        assert labels.setdefault(u,a)==a and labels.setdefault(v,b)==b
        edges[u].append((v,d));edges[v].append((u,d))
    parts=[];phase={}
    for u in range(m):
        if u in D or u in phase:continue
        phase[u]=0;part=[u]
        for x in part:
            for v,d in edges[x]:
                if v in phase:
                    if phase[v]!=phase[x]^d:
                        record['count']=0;return record
                    continue
                phase[v]=phase[x]^d;part.append(v)
        parts.append(part)
    total=0
    for guess in product(*(range(sizes[i]) for i in deleted)):
        record['trials']+=1
        possible=[list(range(a)) for a in sizes]
        for u,x in zip(deleted,guess):possible[u]=[x]
        for u,v,g in checks:
            if u in D:
                possible[v]=[b for b in possible[v] if g[possible[u][0]][b]]
                if not possible[v]:break
            else:
                possible[u]=[a for a in possible[u] if g[a][possible[v][0]]]
                if not possible[u]:break
        else:
            factor=1;picks=[a[0] for a in possible]
            for part in parts:
                if len(part)==1:
                    factor*=len(possible[part[0]]);continue
                ways=0
                for s in (0,1):
                    lists=[[a for a in possible[u] if labels[u][a]==s^phase[u]] for u in part]
                    if all(lists):
                        if not ways:
                            for u,opt in zip(part,lists):picks[u]=opt[0]
                        ways+=prod(map(len,lists))
                factor*=ways
                if not factor:break
            if factor:
                total+=factor
                if not record['chosen']:record['chosen']=picks
    record['count']=total
    return record

def extend(n,F,trace):
    if len(trace['parts'])!=len(set(trace['component'])):return {},None
    sizes=[len(u['options']) for u in trace['parts']]
    if not sizes or min(sizes)<1:return {},None
    result=option_search(sizes,trace['pairs'],96*len(F))
    if not result['chosen']:return result,None
    answer=[None]*n
    for part,opt in zip(trace['parts'],result['chosen']):
        data=part['options'][opt]
        for i,v in zip(part['vertices'],data['base']):answer[i]=int(v)
        for i in data['flips']:answer[i]=1-answer[i]
    assert all(z in (0,1) for z in answer)
    assert all(1<=sum(answer[i] for i in t)<=2 for t in F)
    return result,answer

