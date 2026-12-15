"""Note 14. Project a 3-CNF onto independent choices that leave 2-CNF.

Python 3.12 standard library. Integers encode vectors over GF(2).
A budget refusal is OUTSIDE, never UNSAT. No hidden-key access.
"""
import argparse
from itertools import combinations
from pathlib import Path
import json


def dimacs(n, f):
    return (f"p cnf {n} {len(f)}\n" + "".join(
        " ".join(map(str, c))+" 0\n" for c in f)).encode("ascii")


def read(path):
    n = m = None
    f, c = [], []
    for line in Path(path).read_text().splitlines():
        a = line.split()
        if not a or a[0] == "c":
            continue
        if a[:2] == ["p", "cnf"]:
            if n is not None or len(a) != 4:
                raise ValueError("Expected one p cnf header")
            n, m = map(int, a[2:])
            continue
        for x in map(int, a):
            if x:
                c.append(x)
            else:
                f.append(tuple(c))
                c = []
    if c or n is None or m != len(f):
        raise ValueError("Bad DIMACS")
    return n, f


def validate(n, f):
    if n < 1 or any(len(c)>3 or len(set(map(abs,c)))!=len(c)
                    or any(not 1<=abs(x)<=n for x in c) for c in f):
        raise ValueError("Require 1-based distinct variables in clauses of width 0 to 3")


def satisfies(f, bits):
    return all(any(bits[abs(l)] == int(l>0) for l in c) for c in f)


def xor_rows(f):
    # A clause excludes the assignment with bits 1 on negative signs.
    triples, binary, equations = {}, set(), set()
    for c in f:
        t = tuple(sorted(c,key=abs))
        if len(t)==3:
            mask = sum(1<<i for i,l in enumerate(t) if l<0)
            triples.setdefault(tuple(map(abs,t)),set()).add(mask)
        elif len(t)==2:
            binary.add(t)
        elif t:
            equations.add(((abs(t[0]),),int(t[0]>0)))
        else:
            equations.add(((),1))
    for ids, bad in triples.items():
        for p in range(2):
            if all(z in bad for z in range(8) if z.bit_count()%2==p):
                equations.add((ids,p^1))
        # Resolve exact opposite paddings into binary clauses.
        for z in bad:
            for i in range(3):
                if z^(1<<i) in bad:
                    binary.add(tuple((-v if (z>>j)&1 else v)
                                     for j,v in enumerate(ids) if j!=i))
    for a,b in binary:
        if (-a,-b) in binary:
            equations.add(((abs(a),abs(b)),int((a>0)==(b>0))))
    return sorted(equations)


def affine(n, equations):
    # x_i = v_i . z XOR offsets[i], on all assignments satisfying A x = b.
    piv = {}
    for ids, b in equations:
        m = sum(1<<(x-1) for x in ids)
        while m:
            i = m.bit_length()
            if i not in piv:
                piv[i] = m,b
                break
            m ^= piv[i][0]
            b ^= piv[i][1]
        if not m and b:
            return None
    v,offsets = [0]*(n+1),[0]*(n+1)
    for i in range(1,n+1):
        if i not in piv:
            v[i] = 1<<(i-1)
        else:
            m,b = piv[i]
            m ^= 1<<(i-1)
            while m:
                j = m.bit_length()
                m ^= 1<<(j-1)
                v[i] ^= v[j]
                b ^= offsets[j]
            offsets[i] = b
    return v, offsets, n-len(piv)


def remainder(mask, piv):
    while mask and mask.bit_length() in piv:
        mask ^= piv[mask.bit_length()]
    return mask


def insert(mask, piv):
    m = remainder(mask,piv)
    if m:
        piv[m.bit_length()] = m
    return bool(m)


def rank(vectors):
    piv={}
    for m in vectors:
        insert(m,piv)
    return len(piv)


def cover(f, v, eq):
    # A single pass. Prioritize supports with a detected parity equation.
    supports = {tuple(sorted(map(abs,c))) for c in f if len(c)==3}
    priority = {ids for ids,_ in eq if len(ids)==3}
    piv, chosen = {}, []
    for t in sorted(supports,key=lambda t:(t not in priority,t)):
        if all(remainder(v[i],piv) for i in t):
            chosen.append(t)
            for i in t:
                insert(v[i],piv)
    # Second deterministic candidate: all variables in recognized XOR triples.
    # Use only if it covers every triple and has smaller rank.
    alt={}
    for t in sorted(priority):
        for i in t:
            insert(v[i],alt)
    basic=len(piv)
    if len(alt)<basic and all(any(not remainder(v[i],alt) for i in t) for t in supports):
        piv=alt
    return piv, chosen, basic


def exact(f,v,upper):
    # Only for tiny tests. Choosing one variable in any uncovered triple suffices
    # for an exact branching search. Return the minimum rank, not a timing.
    ts=sorted({tuple(sorted(map(abs,c))) for c in f if len(c)==3})
    def rec(piv,d):
        for t in ts:
            if all(remainder(v[i],piv) for i in t):
                if d==0:
                    return False
                for i in t:
                    fresh=piv.copy()
                    insert(v[i],fresh)
                    if rec(fresh,d-1):
                        return True
                return False
        return True
    return next(d for d in range(upper+1) if rec({},d))


def coordinates(v,piv):
    # Coordinates in a basis of the chosen span. None means unassigned.
    pos = {p:1<<i for i,p in enumerate(piv)}
    ans=[None]*len(v)
    for i,m in enumerate(v[1:],1):
        label=0
        while m and m.bit_length() in piv:
            p=m.bit_length()
            label ^= pos[p]
            m ^= piv[p]
        if m==0:
            ans[i]=label
    return ans


def binary_key(n, f, bits):
    # Restrict the original clauses. They include every source of a parity row.
    # Kosaraju SCCs of the binary implication graph, with iterative DFS.
    graph=[[] for _ in range(2*n)]
    rev=[[] for _ in range(2*n)]
    for c in f:
        rest=[]
        for l in c:
            i=abs(l)
            if bits[i] is None:
                rest.append(2*(i-1)+int(l<0))
            elif bits[i]==int(l>0):
                break
        else:
            if not rest:
                return None
            if len(rest)>2:
                raise AssertionError("Uncovered triple")
            a,b=rest[0],rest[-1]
            graph[a^1].append(b)
            rev[b].append(a^1)
            if a!=b:
                graph[b^1].append(a)
                rev[a].append(b^1)
    seen=bytearray(2*n)
    order=[]
    for u in range(2*n):
        if seen[u]:
            continue
        stack=[u]
        while stack:
            i=stack.pop()
            if i<0:
                order.append(~i)
            elif not seen[i]:
                seen[i]=1
                stack.append(~i)
                stack.extend(graph[i])
    comp=[-1]*(2*n)
    for num,u in enumerate(reversed(order)):
        if comp[u]>=0:
            continue
        comp[u]=num
        stack=[u]
        while stack:
            i=stack.pop()
            for j in rev[i]:
                if comp[j]<0:
                    comp[j]=num
                    stack.append(j)
    for j in range(n):
        a,b=comp[2*j],comp[2*j+1]
        if a==b:
            return None
        if bits[j+1] is None:
            bits[j+1]=int(a>b)
    return bits


def solve(n, f, cap=None, tiny=False, selected=None):
    validate(n,f)
    N=len(dimacs(n,f))*8
    eq=xor_rows(f)
    spec=affine(n,eq)
    res=dict(n=n,m=len(f),N=N,eq=len(eq),nullity='',rounds='',basic='',rank='',pinned='',
             cap=cap if cap is not None else '',attempts=0,status='',key='')
    if spec is None:
        res['status']='UNSAT'
        res['path']='linear contradiction'
        return res
    v,offsets,d=spec
    piv,chosen,basic=cover(f,v,eq)
    if selected is not None:
        piv={}
        for i in selected:
            insert(v[i],piv)
    co=coordinates(v,piv)
    fixed=[i for i in range(1,n+1) if co[i] is not None]
    r=len(piv)
    assert len(chosen)<=r and (selected is not None or r<=3*len(chosen)) and r<=d
    assert all(any(co[abs(l)] is not None for l in c) for c in f if len(c)==3)
    res.update(nullity=d,rounds=len(chosen),basic=basic,rank=r,pinned=len(fixed))
    if tiny:
        opt=exact(f,v,r)
        assert len(chosen)<=opt<=r<=3*opt
        res['opt']=opt
    if cap is not None and r>cap:
        res.update(status="OUTSIDE",path="rank cap")
        return res
    res['path']='binary residual'
    for z in range(1<<r):
        bits=[None]*(n+1)
        for i in fixed:
            bits[i]=offsets[i]^((z & co[i]).bit_count()&1)
        res['attempts']+=1
        model=binary_key(n,f,bits)
        if model is not None:
            if not satisfies(f,model):
                raise AssertionError("Invalid key")
            res.update(status='SAT',key=''.join(map(str,model[1:])))
            return res
    res['status']='UNSAT'
    return res


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument("cnf")
    p.add_argument("--cap",type=int,help="Maximum number of projected bits, default floor(log2 N)")
    p.add_argument("--uncapped",action="store_true",help="May take exponential time")
    a=p.parse_args()
    n,f=read(a.cnf)
    cap=(len(dimacs(n,f))*8).bit_length()-1 if a.cap is None else a.cap
    print(json.dumps(solve(n,f,None if a.uncapped else cap),indent=2))
