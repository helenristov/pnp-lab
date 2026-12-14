"""Standalone proof replay for the three large locks. No import from the solver.
Only emitted positive deductions are needed. A missing deduction is never used."""
from collections import defaultdict
from pathlib import Path
from functools import lru_cache
from itertools import combinations
import json

ROOT=Path(__file__).resolve().parent
def load(name):
    lines=(ROOT/'instances'/(name+'.cnf')).read_text().splitlines()
    n,m=map(int,lines[0].split()[2:])
    rows=[tuple(map(int,t.split())) for t in lines[1:]]
    assert all(len(c)==4 and c[-1]==0 and len(set(map(abs,c[:-1])))==3
               and all(1<=abs(x)<=n for x in c[:-1]) for c in rows)
    assert len(rows)==m
    return n,[c[:3] for c in rows],json.loads((ROOT/'results'/(name+'.json')).read_text())

def reachability(short):
    edges=defaultdict(set)
    for c in short:
        assert len(c) in (1,2)
        x,y=c[0],c[-1]
        edges[-x].add(y)
        edges[-y].add(x)
    @lru_cache(None)
    def reach(l):
        frontier={l}
        visited=set()
        while frontier:
            visited.update(frontier)
            frontier=set().union(*(edges.get(x,()) for x in frontier))-visited
        return visited
    return edges,reach

def check_facts(rows,facts):
    # A trial sets the negation of every literal of a learned clause.
    # Replay by reachability, without SCC code or graph substitutions.
    short=[c for c in rows if len(c)<=2]
    touching=defaultdict(list)
    for c in rows:
        if len(c)==3:
            for lit in c:touching[lit].append(tuple(x for x in c if x!=lit))
    for fact in facts:
        assert 1<=len(fact)<=2 and len(set(map(abs,fact)))==len(fact)
        extra=[(-lit,) for lit in fact]
        for lit in fact:
            extra.extend(touching[lit])
        graph,reach=reachability(short+extra)
        assert any(-v in reach(v) and v in reach(-v) for v in graph),fact
        reach.cache_clear()
    return len(facts)

def keytest(n,rows,bits):
    assert len(bits)==n and set(bits)<={'0','1'}
    assert all(any((bits[abs(x)-1]=='1')==(x>0) for x in c) for c in rows)

def check_groups(name):
    n,f,record=load(name)
    result=record['recovered']
    facts=result['history'][0]['facts']
    count=check_facts(f,facts)
    _,reach=reachability(facts)
    pairs=0
    labels=set()
    for group in result['groups']:
        root=group[0]
        for lit in group:
            assert 1<=abs(lit)<=n and abs(lit) not in labels
            labels.add(abs(lit))
            assert lit in reach(root) and root in reach(lit)
        pairs+=len(group)*(len(group)-1)//2
    assert len(labels)==n and pairs==result['pairs']
    keytest(n,f,result['key'] or record['note04']['key'])
    print(name,count,'first-pass deductions,',pairs,'pair relations and full key verified.')
    return pairs

def check255():
    n,f,record=load('projective255')
    case=record['answer']
    assert n==255 and case['pivot']==1
    assert len({tuple(sorted(p)) for c in f for p in combinations(map(abs,c),2)})==n*(n-1)//2
    total=0
    for branch,pivot in [('zero',-1),('one',1)]:
        rows=[tuple(x for x in c if x!=-pivot) for c in f if pivot not in c]
        facts=case[branch]['history'][0]['facts']
        total+=check_facts(rows,facts)
        _,reach=reachability([c for c in rows if len(c)==2]+facts)
        forced={pivot}
        for i in range(2,n+1):
            for v in (i,-i):
                if -v in reach(v):
                    forced.add(-v)
        # Use only the original clauses to finish propagation.
        while True:
            units=set()
            for c in f:
                if forced.isdisjoint(c):
                    unassigned=[x for x in c if -x not in forced]
                    assert unassigned
                    if len(unassigned)==1:
                        units.add(unassigned[0])
            if not units:break
            forced.update(units)
        assert len(forced)==len(set(map(abs,forced)))==n
        bits=''.join('1' if i in forced else '0' for i in range(1,n+1))
        assert bits==case[branch]['key']
        keytest(n,f,bits)
    zero=case['zero']['key']
    assert all(a!=b for a,b in zip(zero,case['one']['key']))
    group,=case['groups']
    assert sorted(map(abs,group))==list(range(1,n+1))
    assert len({(zero[abs(x)-1]=='1')==(x>0) for x in group})==1
    assert case['pairs']==32385
    print('projective255',total,'conditional deductions. Both keys verified and each is unique in its case.')
    return total

def run():
    assert check_groups('shuffled1152')==27072
    assert check_groups('mixed1120')==21840
    assert check255()==1840

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O.')
    run()
