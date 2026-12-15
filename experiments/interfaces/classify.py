"""Combine experimental passes, independently test the small exhausted graphs,
verify SAT and UNSAT projection tables, and write one verdict per archive input.
"""
import csv
from collections import Counter
from pathlib import Path
from archive import cases
from bounds import graph,check
from verify_rigid import verify as check_map
from cnf import dimacs
from solver import eliminate
from check_table import verify as check_tables


def states(f,k):
    # Alternative forward enumeration. Rebuild neighbors from the original
    # graph using paths whose internal vertices have already been removed.
    src=graph(f)
    start=frozenset(src)
    stage={start}
    total=0
    while stage:
        nxt=set()
        for live in stage:
            total+=1
            if len(live)<=k+1:raise AssertionError('found a legal suffix')
            seen=set()
            near={u:src[u]&live for u in live}
            for x in src:
                if x in live or x in seen:continue
                stack=[x]
                seen.add(x)
                outside=set()
                while stack:
                    for y in src[stack.pop()]:
                        if y in live:outside.add(y)
                        elif y not in seen:
                            stack.append(y)
                            seen.add(y)
                for u in outside:near[u].update(outside-{u})
            for x in live:
                if len(near[x])<=k:nxt.add(live-{x})
        stage=nxt
    return total


def run(out,repo):
    def load(name):
        with (out/(name+'.csv')).open() as src:
            return {r['case']:r for r in csv.DictReader(src)}
    first=load('archive')
    width=load('widths')
    rest=load('retry')
    final=load('exact')
    unified=load('unified')
    rigid=load('rigidity')
    summary=Counter()
    with (out/'classification.csv').open('w',newline='') as dest:
        tab=csv.writer(dest,lineterminator='\n')
        tab.writerow(('case','family','expected','cap','unified','note15','first','stage','verdict','width_or_lower'))
        for name,fam,n,f,label in cases(repo):
            a=first[name]
            k=(8*len(dimacs(n,f))).bit_length()-1
            assert a['case']==name and k==int(a['cap']) and unified[name]['status']==label
            if name in final:
                z,stage=final[name],'exact'
            elif name in rest:
                z,stage=rest[name],'retry'
            elif name in rigid:
                z,stage=width[name],'minor'
            else:
                z,stage=width[name],'first'
            verdict=a['status'] if stage=='first' else 'proved above cap' if stage=='minor' else z['status']
            if verdict=='proved above cap':
                if stage=='exact':
                    assert states(f,k)==int(z['dead'])
                    v=k+1
                else:
                    v=check(f,[tuple(map(int,t.split('>'))) for t in z['minor'].split()])
                    assert v>k
                if stage!='minor':check_map(n,f,z)
                else:assert n==int(rigid[name]['fixed'])  # see verify_rigid.py
            else:
                assert verdict==label
                order=list(map(int,z['order'].split()))
                g=graph(f)
                plan=[]
                for x in order:
                    row=g.pop(x)
                    plan.append((x,row))
                    for y in row:g[y]=(g[y]|row)-{x,y}
                v=max(len(s) for x,s in plan)
                assert v<=k and not g
                steps=[]
                key=eliminate(n,set(map(tuple,f)),plan,steps)
                keystr='' if key is None else ''.join(map(str,key[1:]))
                assert keystr==(a if stage=='first' else z)['key']
                check_tables(n,f,dict(rho=list(range(1,n+1)),steps=steps,key=keystr,status=verdict))
            summary[fam,verdict]+=1
            tab.writerow((name,fam,label,k,label,a['note15'],a['status'],stage,verdict,v))
    print('Final classification',summary,flush=True)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
