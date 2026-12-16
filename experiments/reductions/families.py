"""Test sources. Solvers never import this module. Internal IDs start at 0."""
from itertools import combinations
from random import Random
from collections import Counter
from hashlib import sha256

def plane():
    return [(a,b,c) for a,b,c in combinations(range(9),3)
            if (a+b+c)%3==0 and (a//3+b//3+c//3)%3==0]

def three(k):
    if k==4:return [(i,4+j,8+(i+j)%4) for i in range(4) for j in range(4)]
    assert k>=7
    return [(i,k+(i+j)%k,2*k+(i+2*j)%k) for i in range(k) for j in range(4)]

def cycle(k):
    assert k>=7
    return [(i,(i+1)%(3*k),(i+3)%(3*k)) for i in range(3*k)]+[(i,i+k,i+2*k) for i in range(k)]

def permutations(h,seed):
    r=Random(seed)
    pp=[]
    for _ in range(4):
        p=list(range(h));r.shuffle(p);pp.append(p)
    return pp

def weave(h,seed,mode='both',ports=None):
    """h rings of 8 blocks, 12 variables per block, 16 triples per block."""
    p=ports if ports is not None else permutations(h,seed)
    assert mode in ('both','first','plain')
    M=[0,2,3,1] # nontrivial map of the three nonzero elements of the Klein group
    def v(r,i,kind,t):
        return 96*r+12*(i%8)+4*kind+[t,M[t],t^M[t]][kind]
    f=[]
    for r in range(h):
        for i in range(8):
            k=96*r+12*i
            f.extend((k+a,k+4+b,k+8+(a^b)) for a in range(4) for b in range(4) if M[a]!=b)
            f.append((v(r,i,0,0),v(r,i+1,1,0),v(r,i+2,2,0)))
            f.append((v(r,i,1,1),v(r,i+1,0,1),v(r,i+2,2,1)))
            w=p[i][r] if i<4 else r
            f.append((v(r,i,0,2),v(w,i,1,2),v(r,i,2,2)))
        for i in range(0,8,2):
            a,b,c=[v(r,i,t,3) for t in range(3)]
            d,e,g=[v(r,i+1,t,3) for t in range(3)]
            if i==4 and mode!='plain': f.extend([(a,e,b),(d,c,g)])
            elif i==6 and mode=='both':f.extend([(b,e,c),(d,a,g)])
            else:f.extend([(a,e,c),(d,b,g)])
    return f

def regular(n,f):
    assert len(f)*3==4*n
    assert Counter(v for t in f for v in t)==Counter({v:4 for v in range(n)})
    assert all(len(set(t))==3 for t in f)
    assert len({tuple(sorted(e)) for t in f for e in combinations(t,2)})==len(f)*3

def randomized(n,seed,steps=16):
    """Switch pairs of incidences in a uniform-degree linear source. No uniformity claim."""
    r=Random(seed); f=[list(t) for t in three(n//3)]
    def pairs(t):return {tuple(sorted(e)) for e in combinations(t,2)}
    seen=set().union(*(pairs(t) for t in f))
    done=0
    for _ in range(n*steps):
        i,j=r.sample(range(len(f)),2);a=r.randrange(3);b=r.randrange(3)
        x,y=f[i],f[j]
        if x[a]==y[b] or x[a] in y or y[b] in x:continue
        old=pairs(x)|pairs(y);seen.difference_update(old)
        x[a],y[b]=y[b],x[a]
        new=pairs(x)|pairs(y)
        if len(new)==6 and new.isdisjoint(seen):
            seen.update(new);done+=1
        else:
            x[a],y[b]=y[b],x[a];seen.update(old)
    regular(n,f)
    return list(map(tuple,f)),done

def scrambled(n,f,seed):
    r=Random(seed);order=list(range(n));r.shuffle(order)
    out=[]
    for t in f:
        z=[order[x] for x in t];r.shuffle(z);out.append(tuple(z))
    r.shuffle(out)
    return out

def serialize(n,f):
    return (f'{n} {len(f)}\n'+''.join('%d %d %d\n'%tuple(t) for t in f)).encode()

def digest(n,f):return sha256(serialize(n,f)).hexdigest()


def cylinder(k,kind):
    if kind=='turn':return cycle(k)
    if kind=='straight':lengths=[k]*3
    elif kind=='swap':lengths=[2*k,k]
    else:raise ValueError(kind)
    f=[];pos=0
    for m in lengths:
        f.extend((pos+i,pos+(i+1)%m,pos+(i+3)%m) for i in range(m))
        pos+=m
    return f+[(i,i+k,i+2*k) for i in range(k)]

