"""Recognize signed relationships in width-three CNF. Python reference + optional faster sweep."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import subprocess
import argparse
import json

HERE = Path(__file__).resolve().parent
EXE = HERE / 'sweep'
def norm(c):
    return tuple(sorted(set(c), key=abs))

def normalized(rows):
    out=set()
    for row in rows:
        c=set(row)
        if not any(-x in c for x in c):
            out.add(norm(c))
    return sorted(out,key=lambda c:(len(c),c))

def check(n,f):
    if n<0 or any(len(c)>3 or len(set(map(abs,c)))!=len(c)
            or any(not 1<=abs(x)<=n for x in c) for c in f):
        raise ValueError('Use zero to three distinct variable IDs in 1..n per clause.')

def read(path):
    f, buf, header = [],[],None
    for line in Path(path).read_text(encoding='ascii').splitlines():
        fields=line.split()
        if not fields or fields[0]=='c':
            continue
        if fields[0]=='p':
            if fields[:2]!=['p','cnf'] or len(fields)!=4 or header is not None:
                raise ValueError('Expected one DIMACS header.')
            header=tuple(map(int,fields[2:]))
            continue
        for x in map(int,fields):
            if x:
                buf.append(x)
            else:
                f.append(tuple(buf))
                buf=[]
    if not header or header[1]!=len(f) or buf:
        raise ValueError('Bad header, count or clause terminator.')
    check(header[0],f)
    return header[0],f

def write(path,n,f):
    check(n,f)
    Path(path).write_text(f'p cnf {n} {len(f)}\n'+''.join(
        ' '.join(map(str,c))+' 0\n' for c in f),encoding='ascii')

def two(rows, detail=False):
    """Kosaraju SCCs. Optionally also return every forced literal and signed SCC representative."""
    g=defaultdict(list)
    for c in rows:
        if not c:
            return None
        if len(c)>2:
            raise ValueError('Expected binary clauses and units.')
        a,b=c[0],c[-1]
        g[-a].append(b)
        g[-b].append(a)
    nodes={v for x in g for v in (x,-x)}
    done=set()
    order=[]
    for x in sorted(nodes):
        if x in done:
            continue
        stack=[(x,False)]
        while stack:
            v,leaving=stack.pop()
            if leaving:
                order.append(v)
            elif v not in done:
                done.add(v)
                stack.append((v,True))
                stack.extend((w,False) for w in g.get(v,()) if w not in done)
    cid,groups={},[]
    for x in reversed(order):
        if x in cid:
            continue
        c=len(groups)
        cid[x]=c
        stack=[x]
        group=[]
        while stack:
            v=stack.pop()
            group.append(v)
            # Contraposition gives the reverse adjacency without building another graph.
            for w in g.get(-v,()):
                if -w not in cid:
                    cid[-w]=c
                    stack.append(-w)
        groups.append(group)
    if any(cid[x]==cid[-x] for x in nodes):
        return None
    if not detail:
        return True
    if detail=="model":
        return {x:cid[x]>cid[-x] for x in nodes if x>0}
    # Sinks first. Each bit set at position j records reachability of component j.
    reach=[0]*len(groups)
    for j in range(len(groups)-1,-1,-1):
        mask=1<<j
        for v in groups[j]:
            for w in g.get(v,()):
                mask |= reach[cid[w]]
        reach[j]=mask
    root=[min(group,key=abs) for group in groups]
    mapping={}
    for x in nodes:
        if x<0:
            continue
        a,b=cid[x],cid[-x]
        if (reach[a]>>b)&1:
            mapping[x]=False
        elif (reach[b]>>a)&1:
            mapping[x]=True
        else:
            mapping[x]=root[a]
    return mapping

def candidates(f,mode):
    vs=sorted({abs(x) for c in f for x in c})
    if mode=='all' or any(len(c)<3 for c in f):
        return combinations(vs,2)
    neighbors={v:set() for v in vs}
    for c in f:
        for x in c:
            neighbors[abs(x)].update(map(abs,c))
    # Closed neighborhoods intersect iff the graph distance is at most two.
    return ((v,w) for v in vs for w in sorted(set().union(
        *(neighbors[t] for t in neighbors[v]))) if w>v)

def reference_sweep(f,mode='near'):
    """A clause is rejected only on a 2-SAT contradiction."""
    base=[c for c in f if len(c)<=2]
    trigger=defaultdict(list)
    vs=sorted({abs(x) for c in f for x in c})
    for c in f:
        if len(c)==3:
            for x in c:
                trigger[-x].append(tuple(t for t in c if t!=x))
    results=set()
    tests=0
    failed=set()
    for v in vs:
        for a in (v,-v):
            tests+=1
            if not two(base+[(a,)]+trigger[a]):
                failed.add(a)
                results.add((-a,))
    for v,w in candidates(f,mode):
        for a in (v,-v):
            for b in (w,-w):
                if a in failed or b in failed:
                    continue
                tests+=1
                if not two(base+[(a,),(b,)]+trigger[a]+trigger[b]):
                    results.add((-a,-b))
    return sorted(results-set(base),key=lambda c:(len(c),c)),tests

def sweep(f,mode='near',fast=True):
    if fast and EXE.is_file():
        calls=''.join(' '.join(map(str,c))+' 0\n' for c in f)
        data=subprocess.run([str(EXE),mode],input=calls,capture_output=True,
                            check=True,text=True).stdout.splitlines()
        return sorted((tuple(map(int,t.split())) for t in data[1:]),
                      key=lambda c:(len(c),c)),int(data[0])
    return reference_sweep(f,mode)

def negate(v):
    return not v if type(v) is bool else -v

def lookup(mapping,lit):
    val=mapping.get(abs(lit),abs(lit))
    return val if lit>0 else negate(val)

def substitute(f,mapping):
    rows=[]
    for c in f:
        vals=[lookup(mapping,x) for x in c]
        if not any(v is True for v in vals):
            rows.append([v for v in vals if v is not False])
    return normalized(rows)

def verified(f,key):
    return all(any(key[abs(x)-1]==str(int(x>0)) for x in c) for c in f)

def solve(n,f,rounds=None,mode='near',fast=True,proof=False):
    """A SAT result requires a complete verified key. Only read out after all triples disappear."""
    check(n,f)
    if mode not in ('near','all') or (rounds is not None and rounds<0):
        raise ValueError('Bad mode or round limit.')
    rows=normalized(f)
    mapping={i:i for i in range(1,n+1)}
    history=[]
    tests=added=0
    while True:
        short=[c for c in rows if len(c)<=2]
        ren=two(short,True)
        if ren is None:
            return dict(status='UNSAT',key=None,rounds=len(history),tests=tests,added=added,
                        history=history,free=None,forced=None,links=None,pairs=None,groups=None,
                        fixed=None,triples=None)
        if any(type(x) is bool or x!=v for v,x in ren.items()):
            mapping={i:v if type(v) is bool else lookup(ren,v) for i,v in mapping.items()}
            rows=substitute(rows,ren)
            continue
        # Suppress triples containing a known binary clause.
        short_set=set(short)
        rows=[c for c in rows if len(c)<3 or not any(p in short_set for p in combinations(c,2))]
        triples=sum(len(c)==3 for c in rows)
        if not triples or (rounds is not None and len(history)>=rounds):
            break
        learned,visits=sweep(rows,mode,fast)
        added+=len(learned)
        tests+=visits
        step=dict(tests=visits,learned=len(learned))
        if proof:
            step['facts']=learned
        history.append(step)
        if not learned:
            break
        rows=normalized(rows+learned)
    fixed=[]
    classes=defaultdict(list)
    for i,val in mapping.items():
        if type(val) is bool:
            fixed.append(i if val else -i)
        else:
            classes[abs(val)].append(i if val>0 else -i)
    groups=[v for v in classes.values() if len(v)>=2]
    key=None
    if not triples:
        model=two(rows,detail="model")
        def value(v):
            if type(v) is bool:
                return v
            return model.get(abs(v),False) ^ (v<0)
        key=''.join(str(int(value(val))) for val in mapping.values())
        if not verified(f,key):
            raise AssertionError("Reconstructed key failed.")
    return dict(status='SAT' if key is not None else 'UNKNOWN',key=key,
                rounds=len(history),tests=tests,added=added,history=history,
                free=len(classes),forced=len(fixed),links=sum(len(t)-1 for t in groups),
                pairs=sum(len(t)*(len(t)-1)//2 for t in groups),
                groups=groups,fixed=fixed,triples=triples)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path)
    cli.add_argument('--rounds',type=int,help='Maximum pair sweeps. Omit to reach a fixed point.')
    cli.add_argument('--all',action='store_true',help='Disable the initial distance filter.')
    cli.add_argument('--python',action='store_true',help='Use only the Python implementation.')
    cli.add_argument('--proof',action='store_true',help='List the derived clauses at each round.')
    a=cli.parse_args()
    print(json.dumps(solve(*read(a.file),a.rounds,'all' if a.all else 'near',not a.python,a.proof),indent=2))
