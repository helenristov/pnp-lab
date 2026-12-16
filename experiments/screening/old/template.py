"""Five signed 81-point patches. Only the test generator imports this module."""
from random import Random
from itertools import product
from collections import Counter

def vec(x,d=4):
    return tuple((x//(3**a))%3 for a in range(d))
def idx(x):
    return sum((v%3)*3**a for a,v in enumerate(x))
def op(a,b,f=1,d=4):
    return idx([i+f*j for i,j in zip(vec(a,d),vec(b,d))])
def dot(a,b):
    return sum(i*j for i,j in zip(vec(a),vec(b)))%3
def template(seed=20):
    rng=Random(seed)
    D=[i for i in range(1,81) if i<op(0,i,-1)]
    rng.shuffle(D)
    rec={}
    for a,b in zip(D[::2],D[1::2]):
        lin=rng.choice([i for i in range(1,81) if dot(i,a) and dot(i,b)])
        for d,pol in [(a,1),(b,-1)]:
            for i in range(81):
                j,k=op(i,d),op(i,d,-1)
                if i>min(j,k):continue
                key=tuple(sorted((i,j,k)))
                rec[key]=tuple(pol if dot(x,lin)==1 else -pol for x in key)
    return rec

def change(F,goal,avoid=()):
    # Sign trade on a six-edge incidence cycle. +1 and -1 link point 0
    # directly or inverted to the other 80. 0 creates contradictory links.
    assert goal in (1,-1)
    for X in F:
        if 0 not in X:continue
        for Y in F:
            if 0 not in Y or F[X][0]==F[Y][0]:continue
            for a,b in product(X[1:],Y[1:]):
                if a==b:continue
                Z=tuple(sorted((a,b,op(0,op(a,b),-1))))
                if 0 in Z or any(t in avoid for t in (X,Y,Z)): continue
                if F[X][X.index(a)]==F[Z][Z.index(a)] or F[Y][Y.index(b)]==F[Z][Z.index(b)]:continue
                G=F.copy()
                for row,flip in [(X,(a,0)),(Y,(b,0)),(Z,(a,b))]:
                    G[row]=tuple(-sg if t in flip else sg for t,sg in zip(row,F[row]))
                if len(set(G[Z]))==1:continue
                def need(row):
                    h,u,v=G[row]
                    assert u==v
                    return -u*h
                if (need(X),need(Y))==(goal,goal):
                    return G
    raise RuntimeError('no trade')
def versions():
    f=template()
    a=change(f,1)
    b=change(f,-1,{k for k in f if f[k]!=a[k]})
    return {'free':f,'equal':a,'opposite':b,'conflict':{**a,**{k:v for k,v in b.items() if f[k]!=v}}}
def dim(f):
    return [tuple((i+1)*s for i,s in zip(k,v)) for k,v in f.items()]
def package(f):
    return f'81 {len(f)} 0 4 500000 1\n'+' '.join(str(l) for c in dim(f) for l in c)+'\n'
if __name__=='__main__':
    allpanels=versions()
    for k,f in allpanels.items():
        p=Counter(i for c in dim(f) for i in c)
        print(k,len(f),set(p.values()),[(a,s) for a,s in f.items() if s!=allpanels['free'][a]][:5] if k!='free' else 'panel')
