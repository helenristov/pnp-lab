"""DIMACS and iterative 2-SAT, adapted from LockLab Note 14."""
from pathlib import Path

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
