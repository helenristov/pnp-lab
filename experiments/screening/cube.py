"""Special clean-family theorem. Recover a cube and a larger family from triples.
Only a directly checked lower bound is asserted by this routine on arbitrary inputs."""
from screen import transform
from residual import Parity
from collections import defaultdict, Counter
from itertools import product

def discover(n,F):
    stats,b=transform(n,F)
    lab=b['owner'];col=b['colors']
    if None in col or set(Counter(lab).values())!={12}:return None
    rows=defaultdict(list);D={}
    for t in F:
        members=tuple(sorted({lab[v] for v in t}))
        if len(members)==3:rows[members].append(t)
    for group,ts in rows.items():
        if len(ts)!=2:return None
        equal=[]
        for j in group:
            colors={col[u] for t in ts for u in t if lab[u]==j}
            if len(colors)==1:equal.append((j,next(iter(colors))))
        if len(equal)!=1:return None
        j,c=equal[0]
        if j in D:return None
        D[j]=c
    if len(D)!=len(set(lab)):return None
    P=Parity(len(D))
    def lit(u):
        g=lab[u]
        return (g+1)*(1 if (col[u]-D[g])%3==1 else -1)
    for ts in rows.values():
        for t in ts:
            edge=[lit(v) for v in t if col[v]!=D[lab[v]]]
            if len(edge)!=2 or not P.oppose(*edge):return None
    comps=defaultdict(list);inner=defaultdict(list)
    name=[abs(P.find(g+1)) for g in lab]
    for v,j in enumerate(name):comps[j].append(v)
    for t in F:
        a,b,c=(name[i] for i in t)
        if a==b==c:inner[a].append(t)
    def classify(t,kind):
        if {0,1}.issubset({kind[v] for v in t}):return ()
        fixed=[kind[v] for v in t if kind[v]!=2]
        if len(fixed)!=1:return None
        return (*sorted(v for v in t if kind[v]==2),1-fixed[0])
    owner=[None]*n;typeid=[None]*n;guards=[]
    for h,(id,vs) in enumerate(sorted(comps.items())):
        if len(vs)!=96:return None
        candidates=[]
        for sign in (1,-1):
            local={v:1 if col[v]==D[lab[v]] else 2*int(sign*P.find(lit(v))>0) for v in vs}
            rules=[classify(t,local) for t in inner[id]]
            if None in rules:continue
            guard=[x for x in rules if x]
            if len(guard)==2 and len({v for r in guard for v in r[:2]})==4:
                candidates.append((local,guard))
        if len(candidates)!=1:return None
        typ,needs=candidates[0];guards+=needs
        for v in vs:typeid[v]=typ[v];owner[v]=h
    cert=dict(group=owner,kind=typeid,guards=guards)
    if not check(n,F,cert):return None
    return cert

def check(n,F,cert):
    # Check local product validity without any representation of the construction.
    gid,c,guards=cert['group'],cert['kind'],cert['guards']
    if len(gid)!=n or len(c)!=n or n%96 or set(gid)!=set(range(n//96)):return False
    if Counter(zip(gid,c))!={(i,j):32 for i in range(n//96) for j in range(3)}:return False
    endpoint={};gcount=Counter()
    for i,(u,v,d) in enumerate(guards):
        if not (0<=u<v<n and gid[u]==gid[v] and d in (0,1) and c[u]==c[v]==2):return False
        if u in endpoint or v in endpoint:return False
        endpoint[u]=i;endpoint[v]=i;gcount[gid[u]]+=1
    if gcount!={i:2 for i in range(n//96)}:return False
    for t in F:
        # Check the row for both independent group orientations, including cross-links.
        ids=sorted({gid[v] for v in t})
        for flip in product((0,1),repeat=len(ids)):
            ss=dict(zip(ids,flip))
            fixed={c[v]^ss[gid[v]] for v in t if c[v]!=2}
            if fixed=={0,1}:continue
            flexible=[v for v in t if c[v]==2]
            if len(fixed)!=1 or len(flexible)!=2:return False
            a,b=flexible
            if a not in endpoint or endpoint[a]!=endpoint.get(b):return False
            if (guards[endpoint[a]][2]^ss[gid[a]]) in fixed:return False
    return True

def template(cert):
    x=list(cert['kind'])
    for a,b,d in cert['guards']:x[a]=d
    return ''.join('*' if v==2 else str(v) for v in x)

def covers(F,x):
    return all({'0','1'}<={x[i] for i in row} for row in F)

if __name__=='__main__':
    from solve import read
    import sys
    n,F=read(sys.argv[1]);c=discover(n,F)
    if not c:print('OPEN')
    else:
        s=template(c)
        assert covers(F,s)
        print('Checked independent free bits',s.count('*'))
        print('Certified key subset has size 2^%d times 3^%d'%(29*(n//96),2*(n//96)))
        if len(sys.argv)>2:
            with open(sys.argv[2],'x') as fp:fp.write(s+'\n')

