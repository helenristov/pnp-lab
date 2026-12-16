"""Blind algebraic reduction of a positive NAE hypergraph. No generator imports.
An unsupported instance or a failed sufficient test is OPEN, never UNSAT."""
from itertools import product,combinations
from collections import defaultdict
from math import prod

def good(row,x):
    i,j,k=row
    return not x[i]==x[j]==x[k]

def validate(n,F):
    if n<3 or not F:raise ValueError('Nonempty NAE triples required')
    if any(len(t)!=3 or len(set(t))!=3 or min(t)<0 or max(t)>=n for t in F):
        raise ValueError('Use three distinct IDs in range, starting at 0')

def graph(n,F):
    A=[set() for _ in range(n)]
    for t in F:
        for i,j in combinations(t,2):A[i].add(j);A[j].add(i)
    return A

def labels(A):
    lab=[-1]*len(A);parts=[]
    for i in range(len(A)):
        if lab[i]!=-1:continue
        lab[i]=len(parts);part=[i]
        for u in part:
            for v in A[u]:
                if lab[v]==-1:
                    part.append(v);lab[v]=lab[i]
        parts.append(sorted(part))
    return lab,parts

def add(a,b,c,d):
    # Two disjoint bit sets encode entries 1,2 in each row over F3.
    return (a&~(c|d))|(c&~(a|b))|(b&d),(b&~(c|d))|(d&~(a|b))|(a&c)

def eliminate(n,F):
    """Row echelon form with one augmented column (right side 1)."""
    piv={};consistent=True
    for i,j,k in F:
        a=(1<<i)|(1<<j)|(1<<k)|(1<<n);b=0
        while a|b:
            z=(a|b)&-(a|b);i=z.bit_length()-1
            if i==n:consistent=False;break
            if b&z:a,b=b,a
            if i not in piv:
                piv[i]=(a^z,b);break
            c,d=piv[i];a,b=add(a^z,b,d,c)
    return piv,consistent,[i for i in range(n) if i not in piv]

def back(n,piv,free,trial,homogeneous=False):
    a=0
    b=0 if homogeneous else 1<<n
    for i,t in zip(free,trial):
        if t==1:a|=1<<i
        elif t==2:b|=1<<i
    for i in sorted(piv,reverse=True):
        u,v=piv[i]
        value=-((a&u).bit_count()+(b&v).bit_count()-(a&v).bit_count()-(b&u).bit_count())%3
        if value==1:a|=1<<i
        if value==2:
            if not homogeneous:return None
            b|=1<<i
    return [1 if a&(1<<i) else 2 if b&(1<<i) else 0 for i in range(n)]

def exact_one(n,F,cap):
    piv,ok,free=eliminate(n,F)
    out=dict(d=len(free),consistent=ok,tries=0)
    keys=[]
    if ok and len(free)<=cap:
        for trial in product((0,1),repeat=len(free)):
            out['tries']+=1;x=back(n,piv,free,trial)
            if x is not None:
                assert all(sum(x[i] for i in t)==1 for t in F)
                keys.append(x)
    out['hits']=len(keys)
    return out,keys

def old_color(n,F,limit=4096):
    piv,ok,free=eliminate(n,F)
    # One common shift of all colors. These comparisons use connected inputs
    # or conservatively remove only one shift on disconnected inputs.
    d=len(free)-1
    if 3**d>limit:return 'CAP'
    for y in product(range(3),repeat=d):
        z=back(n,piv,free,(0,)+y,True)
        if all(len({z[i] for i in t})==3 for t in F):
            x=[v==0 for v in z];assert all(good(t,x) for t in F)
            return 'SAT'
    return 'OPEN'

def sections(n,F):
    adj=graph(n,F)
    strong=[{v for v in a if len(a & adj[v])>=2} for a in adj]
    block,bs=labels(strong)
    keep=[t for t in F if len({block[x] for x in t})!=2]
    ring,parts=labels([a|b for a,b in zip(strong,graph(n,keep))])
    return block,bs,keep,ring,parts

def repair(key,rows,interface):
    """Try one flip in each bad row. Keep disjoint incident-row sets."""
    inc=defaultdict(set)
    for j,t in enumerate(rows):
        for i in t:inc[i].add(j)
    bad=[j for j,t in enumerate(rows) if not good(t,key)]
    x=dict(key);chosen=[];touched=set();alternatives=[]
    for j in bad:
        can=[]
        for i in sorted(rows[j]):
            if i in interface or touched & inc[i]:continue
            x[i]^=1
            if all(good(rows[a],x) for a in inc[i]):can.append(i)
            x[i]^=1
        if not can:return None
        c=can[0];x[c]^=1;touched.update(inc[c]);chosen.append(c)
        alternatives.append(can)
    if any(not good(t,x) for t in rows):return None
    return x,chosen,alternatives

def solve(n,F,cap=None):
    """The entry point takes the variable count and positive triples only."""
    validate(n,F)
    if cap is None:cap=min(12,(96*len(F)).bit_length()-1)
    block,bs,keep,ring,parts=sections(n,F)
    m=len(parts)
    inner=[[] for _ in parts];local=[[] for _ in parts]
    pairs=defaultdict(list);interface=set()
    for t in keep:inner[ring[t[0]]].append(t)
    for t in F:
        rp=sorted({ring[i] for i in t})
        if len(rp)==1:local[rp[0]].append(t)
        elif len(rp)==2:
            pairs[tuple(rp)].append(t);interface.update(t)
        else:raise AssertionError('A retained row cannot cross components')
    log=dict(result='OPEN',blocks=len(bs),components=m,kept=len(keep),links=sum(map(len,pairs.values())),
             max_d=0,free_total=0,tries=0,options=0,repairs=0,retained=0,pair_tests=0,reason='')
    trace=dict(block=block,component=ring,parts=[],pairs=[],chosen=[])
    opts=[];allowed=[]
    for t,part in enumerate(parts):
        inv={v:i for i,v in enumerate(part)}
        reduced=[tuple(inv[v] for v in row) for row in inner[t]]
        test,keys=exact_one(len(part),reduced,cap)
        log['free_total']+=test['d'];log['max_d']=max(log['max_d'],test['d'])
        log['tries']+=test['tries']
        details=dict(test=test,vertices=part,options=[])
        choices=[]
        for y in keys:
            a=dict(zip(part,y))
            ans=repair(a,local[t],interface)
            if ans is None:continue
            x,flips,poss=ans
            details['options'].append(dict(base=''.join(map(str,y)),flips=flips,possible=poss))
            choices.append(x)
        trace['parts'].append(details)
        log['options']+=len(choices)
        if not choices:
            log['reason']='no local option' if test['d']<=cap else 'local cap'
            return log,None,trace
        opts.append(choices);allowed.append(set(range(len(choices))))
    for (a,b),rows in sorted(pairs.items()):
        grid=[]
        for i,x in enumerate(opts[a]):
            row=[]
            for j,y in enumerate(opts[b]):
                z=x|y
                row.append(int(all(good(t,z) for t in rows)))
                log['pair_tests']+=1
            grid.append(row)
        trace['pairs'].append([a,b,grid])
        allowed[a]&={i for i,row in enumerate(grid) if sum(row)>=2}
        allowed[b]&={j for j,col in enumerate(zip(*grid)) if sum(col)>=2}
    # Verify that the full Cartesian product is safe, even for unrecognized inputs.
    trace['allowed']=[sorted(x) for x in allowed]
    if any(not x for x in allowed):
        log['reason']='empty common domain';return log,None,trace
    for a,b,grid in trace['pairs']:
        if not all(grid[i][j] for i in allowed[a] for j in allowed[b]):
            log['reason']='unsafe product';return log,None,trace
    z=[None]*n
    for a,picks in enumerate(allowed):
        i=min(picks)
        trace['chosen'].append(i)
        for v,b in opts[a][i].items():z[v]=b
        log['repairs']+=len(trace['parts'][a]['options'][i]['flips'])
    log['retained']=sum(map(len,allowed))
    assert all(b in (0,1) for b in z) and all(good(row,z) for row in F)
    log.update(result='SAT',reason='verified product')
    return log,z,trace

