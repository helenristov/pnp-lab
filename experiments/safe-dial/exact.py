"""Exact variable elimination for Boolean clauses. No target pattern is used.

Without a width cutoff, an eliminated dial with w neighbors uses a table
with 2**w entries. With a cutoff, split a wide problem in two instead.
Try python exact.py instances/blocks28.cnf --tables-only --trace
"""
from dataclasses import dataclass
from itertools import combinations, product
from algebraic_lock import verify, read_cnf, text_bits
from probe import validate, restrict, restore, probe


@dataclass
class Stats:
    width: int = 0
    table_rows: int = 0
    splits: int = 0
    calls: int = 0


def plan(n,f):
    """Pick the current minimum degree. Keep the fill edges in the plan."""
    g={i:set() for i in range(1,n+1)}
    for clause in f:
        for a,b in combinations(map(abs,clause),2):
            g[a].add(b)
            g[b].add(a)
    order=[]
    while g:
        v=min(g,key=lambda a:(len(g[a]),a))
        neighbors=g.pop(v)
        order.append((v,tuple(sorted(neighbors))))
        for u in neighbors:
            g[u].discard(v)
            g[u].update(neighbors-{u})
    return order


def table_solve(n,f,order,stats,trace=None):
    # Operand format is (scope, bytearray of allowed rows), binary
    # indices with the first variable in the low bit.
    factors=[]
    for c in f:
        scope=tuple(map(abs,c))
        table=bytearray([1])*(1<<len(c))
        table[sum((a<0)<<i for i,a in enumerate(c))]=0
        factors.append((scope,table))
    remembered=[]
    for v,neighbors in order:
        here=[entry for entry in factors if v in entry[0]]
        factors=[entry for entry in factors if v not in entry[0]]
        pos={a:i+1 for i,a in enumerate(neighbors)}
        pos[v]=0
        operands=[(tuple(pos[a] for a in scope),allow) for scope,allow in here]
        # 2 marks no extension. A feasible row remembers just one working bit.
        N=1<<len(neighbors)
        policy=bytearray([2])*N
        for row in range(N):
            for bit in (0,1):
                assignment=2*row+bit
                if all(allow[sum(((assignment>>p)&1)<<j for j,p in enumerate(pp))]
                       for pp,allow in operands):
                    policy[row]=bit
                    break
        stats.table_rows+=N
        stats.width=max(stats.width,len(neighbors))
        if trace is not None:
            trace.append(dict(dial=v,neighbors=neighbors,rows=N,feasible=N-policy.count(2)))
        if policy.count(2)==N:
            return None
        remembered.append((v,neighbors,policy))
        if neighbors:
            factors.append((neighbors,bytearray(bit!=2 for bit in policy)))
    result=0
    for v,scope,policy in reversed(remembered):
        idx=sum(((result>>(a-1))&1)<<i for i,a in enumerate(scope))
        assert policy[idx]!=2
        result|=policy[idx]<<(v-1)
    if not verify(f,result):
        raise AssertionError('failed reconstruction')
    return result


def solve_exact(n,f,cutoff=None,trace=None):
    """Return a verified key or None. Complete in either mode.
    A nonnegative cutoff bounds table width by using exact branching.
    """
    validate(n,f)
    if cutoff is not None and cutoff<0:
        raise ValueError('Use a nonnegative cutoff.')
    stats=Stats()
    # Iterative stack also supports long sequences of splits.
    pending=[(n,f,list(range(1,n+1)),{})]
    while pending:
        k,g,labels,fixed=pending.pop()
        stats.calls+=1
        if any(not c for c in g):
            continue
        if not g:
            key=0
        else:
            order=plan(k,g)
            if cutoff is not None and max(len(S) for _,S in order)>cutoff:
                # Unit propagation if available, else most frequent dial.
                shortest=min(g,key=len)
                occurrences=[0]*(k+1)
                for c in g:
                    for v in c:
                        occurrences[abs(v)]+=1
                if len(shortest)==1:
                    pivot=abs(shortest[0])
                    choices=(int(shortest[0]>0),)
                else:
                    pivot=occurrences.index(max(occurrences))
                    choices=(1,0)
                    stats.splits+=1
                for bit in choices:
                    rem,h=restrict(k,g,{pivot:bit})
                    pending.append((k-1,h,[labels[j-1] for j in rem],
                                    {**fixed,labels[pivot-1]:bit}))
                continue
            key=table_solve(k,g,order,stats,trace)
        if key is not None:
            full=restore(fixed,labels,key)
            if not verify(f,full):
                raise AssertionError("Invalid returned key")
            return full,stats
    return None,stats


if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--budget',type=int,default=3)
    p.add_argument('--tables-only',action='store_true',help='Skip the algebraic probes')
    p.add_argument('--trace',action='store_true')
    p.add_argument('--cutoff',type=int,default=15,help='Branch instead of tables above this width. -1 removes cutoff.')
    args=p.parse_args()
    n,f=validate(*read_cnf(args.file))
    status='UNKNOWN'
    if not args.tables_only:
        status,key,groups,branches,fixed=probe(n,f,args.budget)
        print('Probes',status,'groups',groups,'branches',branches,'forced',fixed)
    if status=='UNKNOWN':
        trace=[] if args.trace else None
        key,stats=solve_exact(n,f,None if args.cutoff==-1 else args.cutoff,trace)
        print(stats)
        if trace is not None:
            for step in trace: print(step)
    print('UNSAT' if key is None else 'SAT '+(text_bits(key,n) if n else ''))
