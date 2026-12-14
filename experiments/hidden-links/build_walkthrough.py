"""Produce a single offline page. Derive the shortest conflict witness for each displayed arrow."""
from collections import defaultdict, deque
import json
from links import HERE, read, verified

PATHS = [[1,46,-130,-689,209,-1098], [-1098,676,-774,-481,-1127,1]]

def witness(f,a,b):
    assumptions={a,-b}
    graph=defaultdict(list)
    for index,row in enumerate(f,1):
        if not assumptions.isdisjoint(row):
            continue
        reduced=[x for x in row if -x not in assumptions]
        if len(reduced)==3:
            continue
        x,y=reduced[0],reduced[-1]
        graph[-x].append((y,index))
        graph[-y].append((x,index))
    def shortest(start):
        todo=deque([start])
        parent={start:None}
        while todo:
            v=todo.popleft()
            for w,idx in graph.get(v,()):
                if w in parent:
                    continue
                parent[w]=(v,idx)
                if w==-start:
                    chain=[]
                    while w!=start:
                        prev,i=parent[w]
                        chain.append((prev,w,i))
                        w=prev
                    return chain[::-1]
                todo.append(w)
        return None
    pairs=[]
    for h in sorted({abs(x) for x in graph}):
        first,second=shortest(h),shortest(-h)
        if first and second:
            pairs.append((first,second))
    pair=min(pairs,key=lambda p:sum(map(len,p)))
    for chain in pair:
        for x,y,i in chain:
            # Assuming x and not y would violate this original clause.
            assert all(-v in assumptions|{x,-y} for v in f[i-1])
    return pair

def data():
    n,f=read(HERE/'instances/shuffled1152.cnf')
    answer=json.loads((HERE/'results/shuffled1152.json').read_text())['recovered']
    facts=answer['history'][0]['facts']
    assert (n,len(f))==(1152,11520)
    assert not any({1,1098}<=set(map(abs,c)) for c in f)
    keys=[]
    for bit in '01':
        key=list(answer['key'])
        if key[0]!=bit:
            for x in next(g for g in answer['groups'] if 1 in g):
                key[abs(x)-1]=str(1-int(key[abs(x)-1]))
        key=''.join(key)
        assert key[0]==bit!=key[1097] and verified(f,key)
        keys.append(key)
    proofs=[]
    for chain in PATHS:
        row=[]
        for a,b in zip(chain,chain[1:]):
            assert sorted((-a,b),key=abs) in facts
            row.append(witness(f,a,b))
        proofs.append(row)
    return dict(paths=PATHS,proofs=proofs,clauses=f,keys=keys)

def render():
    template=(HERE/'walkthrough.html.in').read_text(encoding='utf8')
    blob=json.dumps(data(),separators=(',',':'))
    assert '<' not in blob and template.count('__EVIDENCE__')==1
    return template.replace('__EVIDENCE__',blob)

def build():
    target=HERE/'build'/'Follow-the-Link.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(render(),encoding='utf8')
    print('Created',target)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    build()
