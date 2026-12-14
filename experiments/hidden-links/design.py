"""Deterministic blind inputs. Only solve() receives the clauses, never the hiding map."""
from itertools import combinations,product
from random import Random
from links import HERE,read,write

def shuffle(n,f,rng):
    names=list(range(1,n+1))
    rng.shuffle(names)
    names=[x if rng.getrandbits(1) else -x for x in names]
    hidden=[]
    for c in f:
        row=[names[abs(x)-1]*(1 if x>0 else -1) for x in c]
        rng.shuffle(row)
        hidden.append(tuple(row))
    rng.shuffle(hidden)
    return hidden,names

def bridge(a,b,h,r,s,t,u):
    # a=1,b=0 activates h -> r -> s -> not h and not h -> t -> u -> h.
    return [(-a,-h,r),(b,-r,s),(b,-s,-h),(-a,h,t),(-a,-t,u),(b,-u,h)]

def hidden(k=24,width=48,seed=73129,core=(),noise=4):
    if k<1 or width<16 or noise not in range(0,9):
        raise ValueError('Use k >= 1, width >= 16 and 0..8 extra clauses per variable.')
    rng=Random(seed)
    n=k*width
    groups=[list(range(i*width+1,(i+1)*width+1)) for i in range(k)]
    rows=[];seen=set()
    def insert(cc):
        supports={tuple(sorted(map(abs,c))) for c in cc}
        if len(supports)!=len(cc) or supports & seen:
            return False
        seen.update(supports)
        rows.extend(cc)
        return True
    for g in groups:
        for a,b in zip(g,g[1:]+g[:1]):
            pool=[x for x in g if x!=a and x!=b]
            for _ in range(2000):
                if insert(bridge(a,b,*rng.sample(pool,5))):
                    break
            else: raise ValueError('Try a larger width')
    # Each decoy is true on the intended code: the first two literals are opposite twins.
    for _ in range(n*noise):
        for _ in range(2000):
            a,b=rng.sample(rng.choice(groups),2)
            z=rng.randint(1,n)
            if z not in (a,b) and insert([(a,-b,rng.choice([z,-z]))]):
                break
        else: raise ValueError('Too many decoys')
    for c in core:
        for _ in range(2000):
            if insert([tuple((1 if x>0 else -1)*rng.choice(groups[abs(x)-1]) for x in c)]):
                break
        else: raise ValueError('Cannot place core')
    f,names=shuffle(n,rows,rng)
    return n,f,[[names[i-1] for i in g] for g in groups]

def padded(n,cycle=True):
    rows=[]
    for i in range(n-int(not cycle)):
        a,b,c=i+1,(i+1)%n+1,(i+2)%n+1
        rows.extend([(-a,b,c),(-a,b,-c)])
    return n,rows

def projective(seed=17455,n=31):
    if n<3 or n & (n+1):
        raise ValueError('Use 2**d - 1 positive labels.')
    lines=[(i,j,i^j) for i,j in combinations(range(1,n+1),2) if j < (i^j)]
    rng=Random(seed)
    patterns=[p for p in product((-1,1),repeat=3) if len(set(p))>1]
    rows=[tuple(s*abs(x) for x,s in zip(c,rng.choice(patterns))) for c in lines]
    f,names=shuffle(n,rows,rng)
    return n,f,names

def samples():
    for seed,sizes in ((20261213,range(4,10)),(20261214,(10,12,14,16)),(20261215,(20,24,32,48,64))):
        rng=Random(seed)
        for n in sizes:
            candidates=[tuple(s*i for s,i in zip(p,u)) for u in combinations(range(1,n+1),3)
                        for p in product((-1,1),repeat=3)]
            for ident in range(1,101):
                yield seed,n,ident,rng.sample(candidates,4*n)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=str)
    p.add_argument('--groups',type=int,default=24)
    p.add_argument('--width',type=int,default=48)
    p.add_argument('--seed',type=int,default=73129)
    args=p.parse_args()
    from pathlib import Path
    if Path(args.file).exists():p.error('Use a new output path.')
    n,f,_=hidden(args.groups,args.width,args.seed)
    write(args.file,n,f)
