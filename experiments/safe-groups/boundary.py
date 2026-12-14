"""Defer entire components if each boundary row leaves a satisfiable 2-CNF.

No known partition or parity structure is supplied. Components are found in
the co-occurrence (primal) graph. All nontrivial 3-literal clauses touching
a candidate must meet its boundary. There are no SAT oracle calls.
"""
from dataclasses import dataclass
from itertools import combinations,product
from safe_groups import variables, validate, verify, reduce_lock, bit_string, read_cnf
import argparse
import json


def two_sat(scope, rows):
    """Iterative Kosaraju on the implication graph. Return a key or None."""
    graph = {v*s:[] for v in sorted(scope) for s in (-1,1)}
    back = {u:[] for u in graph}
    for c in rows:
        if not c:
            return None
        if len(c)>2:
            raise ValueError("Expected a 2-CNF")
        a,b = c[0],c[-1]
        graph[-a].append(b)
        graph[-b].append(a)
        back[b].append(-a)
        back[a].append(-b)
    order,seen = [],set()
    for root in graph:
        stack = [(root,False)]
        while stack:
            v,exit_now = stack.pop()
            if exit_now:
                order.append(v)
            elif v not in seen:
                seen.add(v)
                stack.append((v,True))
                stack.extend((w,False) for w in graph[v] if w not in seen)
    component = {}
    for label,root in enumerate(reversed(order)):
        stack = [root]
        while stack:
            v = stack.pop()
            if v not in component:
                component[v] = label
                stack.extend(back[v])
    if any(component[v]==component[-v] for v in scope):
        return None
    key = {v:int(component[v]>component[-v]) for v in sorted(scope)}
    if not verify(rows,key):
        raise AssertionError("2-SAT reconstruction failed")
    return key


@dataclass
class Table:
    inside: tuple[int,...]
    outside: tuple[int,...]
    choices: dict[tuple[int,...], tuple[int,...]]
    removed: list[tuple[int,...]]


def make_table(inside, touched):
    """Require an extension for every possible input at the outside dials."""
    internal = set(inside)
    outside = tuple(sorted(variables(touched)-internal))
    inside = tuple(sorted(inside))
    if not inside or len(outside)>2 or any(sum(abs(x) in internal for x in c)>2 for c in touched):
        return None
    choices = {}
    for word in product((0,1),repeat=len(outside)):
        fixed = dict(zip(outside,word))
        reduced = [tuple(x for x in c if abs(x) in internal) for c in touched
                   if not any(fixed.get(abs(x))==int(x>0) for x in c)]
        key = two_sat(inside,reduced)
        if key is None:
            return None
        if not verify(touched, fixed | key):
            raise AssertionError("Bad boundary witness")
        choices[word] = tuple(key[v] for v in inside)
    return Table(inside,outside,choices,touched)


def find_table(f):
    vs = sorted(variables(f))
    adj = {v:set() for v in vs}
    # Bit k records that clause k is ternary and mentions this dial.
    masks = dict.fromkeys(vs,0)
    for i,c in enumerate(f):
        scope = set(map(abs,c))
        for v in scope:
            adj[v].update(scope-{v})
            if len(c)==3:
                masks[v] |= 1 << i
    # A vertex in three triples with disjoint pairs of neighbors would
    # require at least three boundary vertices to hit all those triples.
    occupied = {v:set() for v in vs}
    disjoint = dict.fromkeys(vs,0)
    for c in f:
        if len(c)!=3:
            continue
        scope = set(map(abs,c))
        for v in scope:
            pair = scope-{v}
            if occupied[v].isdisjoint(pair):
                occupied[v].update(pair)
                disjoint[v] += 1
    candidates = [v for v in vs if disjoint[v] < 3]
    if not candidates:
        return None
    for width in (0,1,2):
        for boundary in combinations(vs,width):
            cover = 0
            for v in boundary:
                cover |= masks[v]
            # If one internal dial touches a triple missing the boundary,
            # all three dials lie inside the component. It cannot qualify.
            unseen = {v for v in candidates if v not in boundary and not (masks[v] & ~cover)}
            while unseen:
                seed = min(unseen)
                group = {seed}
                unseen.remove(seed)
                stack = [seed]
                valid = True
                while stack:
                    v = stack.pop()
                    for w in adj[v]:
                        if w in unseen:
                            unseen.remove(w)
                            group.add(w)
                            stack.append(w)
                        elif w not in group and w not in boundary:
                            valid = False
                if valid:
                    touched = [c for c in f if any(abs(x) in group for x in c)]
                    table = make_table(group,touched)
                    if table is not None:
                        return table
    return None


def strip(f):
    tables = []
    rest = list(map(tuple,f))
    while rest:
        t = find_table(rest)
        if t is None:
            break
        tables.append(t)
        internal = set(t.inside)
        rest = [c for c in rest if internal.isdisjoint(map(abs,c))]
    return tables,rest


def lift(tables,bits):
    bits = dict(bits)
    for t in reversed(tables):
        word = tuple(bits[v] for v in t.outside)
        bits.update(dict(zip(t.inside,t.choices[word])))
        if not verify(t.removed,bits):
            raise AssertionError("Table reconstruction failed.")
    return bits


def reduce_all(n,f,cap=5):
    """One boundary pass to exhaustion, followed by bounded groups and deferral."""
    validate(n,f)
    tables,rest = strip(f)
    groups = reduce_lock(n,rest,cap,defer=True)
    return tables,groups


def report(n,f,cap=5,details=False):
    tables,groups = reduce_all(n,f,cap)
    key = None
    if not groups.rest:
        out = lift(tables,groups.extend())
        if not verify(f,out):
            raise AssertionError("Bad final key.")
        key = bit_string(n,out)
    result = dict(n=n, clauses=len(f), tables=len(tables),
                  table_dials=sum(len(t.inside) for t in tables),
                  table_clauses=sum(len(t.removed) for t in tables),
                  group_steps=len(groups.steps), active_left=len(variables(groups.rest)),
                  clauses_left=len(groups.rest), status='SAT' if key is not None else 'UNKNOWN', key=key)
    if details:
        result['witnesses']=[dict(inside=t.inside, outside=t.outside,
                              choices=[dict(given=a,set_to=b) for a,b in t.choices.items()])
                              for t in tables]
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file')
    cli.add_argument('--cap',type=int,default=5)
    cli.add_argument('--tables',action='store_true')
    args=cli.parse_args()
    print(json.dumps(report(*read_cnf(args.file),args.cap,args.tables),indent=2))
