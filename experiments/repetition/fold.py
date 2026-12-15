"""LockLab Note 15. Exact two-boundary reductions on raw CNF."""
import argparse,json
from collections import Counter
from itertools import product
from pathlib import Path
from blocks import plan,optimum
from cnf import read,dimacs,validate,binary_key,satisfies
from reuse import Reuse,normal


def contract(f,enable=True):
    # Index by original clause, without deleting duplicates beforehand.
    occ={}
    for j,c in enumerate(f):
        for x in c:
            occ.setdefault(abs(x),[]).append((j,x))
    peak=max(map(len,occ.values()),default=0)
    hubs={i for i,z in occ.items() if len(z)==peak}
    links=[[] for c in f]
    hidden=set()
    if enable:
        for i,z in occ.items():
            if len(z)==2 and z[0][1]==-z[1][1]:
                (a,x),(b,y)=z
                links[a].append((b,x))
                links[b].append((a,y))
                hidden.add(i)
    if not hidden:
        return normal(f),[],hubs,0
    seen=set()
    rows=[]
    groups=[]
    for root in range(len(f)):
        if root in seen:
            continue
        if not links[root]:
            rows.append(f[root])
            continue
        todo=[root]
        seen.add(root)
        ext=set()
        vertices=[]
        degrees=0
        while todo:
            j=todo.pop()
            vertices.append(j)
            ext.update(x for x in f[j] if abs(x) not in hidden)
            degrees+=len(links[j])
            for i,_ in links[j]:
                if i not in seen:
                    seen.add(i)
                    todo.append(i)
        cyclic=degrees//2>=len(vertices)
        if not cyclic and not any(-x in ext for x in ext):
            rows.append(tuple(ext))
        groups.append((vertices,cyclic))
    return normal(rows),(links,groups,hidden),hubs,len(hidden)


def lift(x,f,recipe):
    if not recipe:
        return
    links,groups,hidden=recipe
    def tree(root):
        marked={root}
        used=set()
        todo=[root]
        spare=None
        while todo:
            j=todo.pop()
            for i,lit in links[j]:
                v=abs(lit)
                if i not in marked:
                    x[v]=int(lit<0) # satisfy the child
                    marked.add(i)
                    used.add(v)
                    todo.append(i)
                elif v not in used:
                    spare=(j,lit)
        return spare,used
    for verts,cyclic in groups:
        if cyclic:
            extra,used=tree(verts[0])
            root,sign=extra
            # Keep that spanning tree. Reorient its edges away from root.
            seen={root}
            todo=[root]
            x[abs(sign)]=int(sign>0)
            while todo:
                j=todo.pop()
                for i,lit in links[j]:
                    if i not in seen and abs(lit) in used:
                        seen.add(i)
                        todo.append(i)
                        x[abs(lit)]=int(lit<0)
        else:
            root=next(j for j in verts if any(abs(t) not in hidden and
                      x[abs(t)]==int(t>0) for t in f[j]))
            tree(root)


def remap(c,names):
    return tuple(names[abs(t)] if t>0 else -names[abs(t)] for t in c)


def route(row,where,buckets):
    t=min((where.get(abs(x),len(buckets)-1) for x in row),default=len(buckets)-1)
    buckets[t].append(row)
    return t


def solve(n,f,cap=None,caching=True,merge=True,trace=None,width=False,limit=64):
    validate(n,f)
    N=8*len(dimacs(n,f))
    default=N.bit_length()-1
    cap=default if cap is None else cap
    if cap<0:
        raise ValueError("Negative cap")
    rows,recipe,hubs,compressed=contract(f,merge)
    seq,left=plan(rows,cap,hubs)
    result=dict(n=n,m=len(f),bits=N,cap=cap,contracted=compressed,
                projected=len(rows),blocks=len(seq),largest=max((len(u) for u,_ in seq),default=0),
                wide_left=left)
    if width:
        result['optimum']=optimum(rows,hubs)
    stats=Counter({k:0 for k in ('rows','trivial','queries','hits','fresh','local_trials',
                                  'mapping_nodes','rejected','forbidden')})
    if left:
        return result|dict(stats)|dict(residual='',status='OUTSIDE',key='')
    cache=Reuse(stats,caching,limit)
    where={x:j for j,(u,_) in enumerate(seq) for x in u}
    buckets=[[] for _ in range(len(seq)+1)]
    for row in rows:
        route(row,where,buckets)
    records=[]
    for j,(u,s) in enumerate(seq):
        names={x:i+1 for i,x in enumerate(u)}
        block=buckets[j]
        choices={}
        log=[]
        for state in product((0,1),repeat=len(s)):
            fix=dict(zip(s,state))
            local=[]
            for row in block:
                if any(abs(x) in fix and int(x>0)==fix[abs(x)] for x in row):
                    continue
                local.append(remap([t for t in row if abs(t) not in fix],names))
            key,event=cache.query(len(u),local)
            stats['rows']+=1
            if key is None:
                bad=tuple(-x if bit else x for x,bit in zip(s,state))
                if route(bad,where,buckets)<=j:
                    raise ValueError('Non-advancing elimination')
                stats['forbidden']+=1
            else:
                choices[state]=key
            if trace is not None:
                log.append(dict(boundary_values=state,local_clauses=local,
                                action=event,local_key=key))
        if trace is not None:
            trace.append(dict(private=u,boundary=s,clauses=block,table=log))
        records.append((u,s,choices))
    remaining=normal(buckets[-1])
    ids=sorted({abs(t) for c in remaining for t in c})
    names={x:i+1 for i,x in enumerate(ids)}
    answer=binary_key(len(ids),[remap(c,names) for c in remaining],[None]*(len(ids)+1))
    if trace is not None:
        trace.append(dict(residual=remaining,binary_dials=ids,binary_solution=answer[1:] if answer else None))
    result.update(stats)
    result['residual']=len(remaining)
    if answer is None:
        return result|dict(status='UNSAT',key='')
    x=[0]*(n+1)
    for i in ids:
        x[i]=answer[names[i]]
    for u,s,choices in reversed(records):
        key=choices[tuple(x[i] for i in s)]
        for i,bit in zip(u,key,strict=True):
            x[i]=bit
    if not satisfies(rows,x):
        raise AssertionError('Projection lift failed')
    lift(x,f,recipe)
    if not satisfies(f,x):
        raise AssertionError('Key rejected by original clauses')
    return result|dict(status='SAT',key=''.join(map(str,x[1:])))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('cnf')
    cli.add_argument('--cap',type=int,help='Default floor(log2 canonical DIMACS bits)')
    cli.add_argument('--no-cache',action='store_true')
    cli.add_argument('--no-contraction',action='store_true')
    cli.add_argument('--width',action='store_true',help='Also compute the exact structural optimum')
    cli.add_argument('--trace',type=Path,help='Write a replayable table log to this path')
    cli.add_argument('--key',type=Path,help='Write the key to this path if SAT')
    args=cli.parse_args()
    n,f=read(args.cnf)
    trace=[] if args.trace else None
    r=solve(n,f,args.cap,not args.no_cache,not args.no_contraction,trace,args.width)
    if args.trace:
        args.trace.write_text(json.dumps(dict(result=r,steps=trace),indent=2)+'\n')
    if args.key and r['key']:
        args.key.write_text(r['key']+'\n')
    if len(r['key'])>100:
        r['key']=r['key'][:60]+'... (checked, use --key to export)'
    print(json.dumps(r,indent=2))
