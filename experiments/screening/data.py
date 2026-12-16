"""Study inputs and labels for audits. The solver never imports this file."""
import csv,sys
from pathlib import Path
from random import Random
from itertools import combinations
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'old'))
from families import weave,randomized,regular,scrambled,digest

from storage import unpack,pack,writecsv
def historical(control=False):
    for d in csv.DictReader((ROOT/'old/rescue.csv').open()):
        if d['phase']!=('random' if control else 'fresh'):continue
        n,s,k=map(int,(d['n'],d['seed'],d['edits']))
        F=randomized(n,s)[0] if control else quickchange(n,weave(n//96,s+16),s,k)[0]
        assert digest(n,F)==d['sha256']
        yield d,n,F
def tag(n,s,F,base,ops):
    rng=Random(s);vert=list(range(n));rng.shuffle(vert)
    rowids=list(range(len(F)))
    for _ in rowids:rng.shuffle([1,2,3])
    rng.shuffle(rowids)
    assert sorted(rowids)==list(range(len(F)))
    changed={pos for i,u,j,v in ops for pos in (i,j)}
    original=[{vert[i] for i in row} for row in base]
    assert all((original[j]!=set(row))==(j in changed) for j,row in zip(rowids,F))
    owner=[None]*n
    for v,w in enumerate(vert):owner[w]=v//12
    return [j in changed for j in rowids],[len(set(owner[i] for i in row)) for row in F],owner

def known(i):return int(i%12<4 or i%96==77)
def quickchange(n,base,s,k,same=False,external=False):
    """Same sequence of legal switches as old/stress.py for ordinary panels.
    Only re-evaluate the two modified rows instead of rescanning every pair."""
    r=Random(s);G=base[:];used=set();ops=[]
    def edges(t):return {tuple(sorted(z)) for z in combinations(t,2)}
    pairs={e for t in G for e in edges(t)}
    pool=[i for i,t in enumerate(G) if len({v//12 for v in t})>1] if external else range(len(G))
    for _ in range(k):
        for attempt in range(10000):
            i,j=r.sample(pool,2)
            if i in used or j in used:continue
            u,v=r.randrange(3),r.randrange(3)
            if G[i][u] in G[j] or G[j][v] in G[i]:continue
            if same and (known(G[i][u])!=known(G[j][v])):continue
            a,b=list(G[i]),list(G[j])
            a[u],b[v]=b[v],a[u]
            was=edges(G[i])|edges(G[j]);will=edges(a)|edges(b)
            if len(will)!=6 or not (will-was).isdisjoint(pairs):continue
            pairs.difference_update(was);pairs.update(will)
            G[i]=tuple(a);G[j]=tuple(b)
            used.update([i,j]);ops.append([i,u,j,v]);break
        else:raise ValueError('No legal switch')
    regular(n,G)
    return scrambled(n,G,s+17),ops

