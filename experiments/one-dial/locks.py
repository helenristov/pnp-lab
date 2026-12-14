"""Strict 3-CNF input sets. Only clauses and names are read here."""
from pathlib import Path
from itertools import combinations,product
import random,json,hashlib

ROOT=Path(__file__).resolve().parent
N=64
M=256
SEEDS={'fresh':14012613,'additional':78300641,'holdout':411260713,'larger':510620863}
def size(name):
    return 80 if name.startswith('larger') else 64

def sample(name,count=100):
    if name=='prior':
        for i,line in enumerate((ROOT/'inputs/prior.jsonl').read_text().splitlines(),1):
            yield f'prior-{i:03d}',[tuple(c) for c in json.loads(line)['rows']]
        return
    n=size(name)
    gen=random.Random(SEEDS[name])
    triples=[(a*i,b*j,c*k) for a,b,c in combinations(range(1,n+1),3)
                 for i,j,k in product((1,-1),repeat=3)]
    for i in range(1,count+1):
        yield f'{name}-{i:03d}',gen.sample(triples,4*n)

def formulas(group='original'):
    batches={'original':('prior','fresh','additional'),'holdout':('holdout',),'larger':('larger',),
             'all':('prior','fresh','additional','holdout','larger')}[group]
    for batch in batches:
        for name,formula in sample(batch):
            assert len(formula)==len(set(formula))==4*size(name)
            yield name,formula

def digest(formula):
    return hashlib.sha256(json.dumps(formula,separators=(',',':')).encode()).hexdigest()
def literals(n):
    return [s*i for i in range(1,n+1) for s in (-1,1)]
def threats(f,t):
    return [(j,tuple(v for v in c if v!=-t)) for j,c in enumerate(f,1) if -t in c]
def holds(x,v):
    return bool(x&(1<<(abs(v)-1)))==(v>0)
def valid(f,x):
    return all(any(holds(x,v) for v in c) for c in f)
def key(x,n=N):
    return f'{x:0{n}b}'[::-1]
def read(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines()]
def write(out,row):
    print(json.dumps(row,sort_keys=True,separators=(',',':')),file=out,flush=True)
