"""Reproduce the Paper 06 unsatisfiable 2-CNF counterexample on two pinned LockLab builds."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import random
from pathlib import Path
import io
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def stage(repo, dest):
    lines = (HERE / "sources.sha256").read_text().splitlines()
    assert len(lines) == 16
    for line in lines:
        digest, name = line.split()
        rel = Path(name)
        assert not rel.is_absolute() and ".." not in rel.parts
        data = (repo / rel).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Different source file: " + name)
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def build(root, engine):
    if engine == "Unified":
        loc = root / "benchmarks/unified/locklab.py"
        spec = importlib.util.spec_from_file_location("original_unified", loc)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.Solver()
    sys.path.insert(0, str(root / "solvers"))
    from fast import Fast, Adapter
    base = Adapter()
    return base if engine == "Rewrite" else Fast(base)




def build_case(w, k, connected):
    # In canonical order, variables 1 to 3 are the contradictory core.
    f = [(1, 2), (1, -2), (-1, 3), (-1, -3)]
    for j in range(k):
        group = list(range(4+w*j, 4+w*(j+1)))
        # All other members for w=4. Forward offsets 1, 2, 3 for w=7.
        f += [(-x, group[(i+q) % w]) for i, x in enumerate(group) for q in (1, 2, 3)]
    n = 3+w*k
    if connected:
        s,t,u = n+1, n+2, n+3
        f += [(-s,t), (-t,u), (-u,s), (s,1)]
        f += [row for x in range(4,n+1) for row in ((s,x),(t,-x))]
        n += 3
    return n, f


def rename(n, f, seed):
    if seed == 0:
        return f
    rng = random.Random(20261219 + seed)
    idx = list(range(1, n+1))
    rng.shuffle(idx)
    flip = {j: rng.choice((1,-1)) * idx[j-1] for j in range(1,n+1)}
    lit = lambda x: flip[abs(x)] if x>0 else -flip[-x]
    rows = [(lit(x),lit(y)) for x,y in f]
    rng.shuffle(rows)
    return [row if rng.getrandbits(1) else row[::-1] for row in rows]


def check_graph(n, f, k, w, connected):
    # Independent small-instance oracle via explicit reachability.
    assert len(f)==(5*w*k+8 if connected else 3*w*k+4)
    assert len(set(map(frozenset, f)))==len(f)
    indices = set(range(1,n+1))
    graph = {x:set() for x in indices | {-v for v in indices}}
    primal = {x:set() for x in indices}
    for a,b in f:
        assert abs(a)!=abs(b)
        primal[abs(a)].add(abs(b))
        primal[abs(b)].add(abs(a))
        graph[-a].add(b)
        graph[-b].add(a)
    assert all(graph.values())  # Both polarities occur.
    def reach(g,x):
        seen = {x}
        pending = [x]
        while pending:
            for y in g[pending.pop()]:
                if y not in seen:
                    pending.append(y)
                    seen.add(y)
        return seen
    assert (len(reach(primal,1))==n)==connected
    paths = {x:reach(graph,x) for x in graph}
    sccs = {frozenset(y for y in paths[x] if x in paths[y]) for x in graph}
    dual = lambda s: frozenset(-x for x in s)
    assert all(dual(s) in sccs for s in sccs)
    bad = [s for s in sccs if s==dual(s)]
    assert len(bad)==1 and len(bad[0])==6   # exactly one contradictory SCC
    h = (len(sccs)-len(bad))//2
    assert h==k+int(connected)
    return h


def check_one(solver,engine,w,k,connected,seed):
    n,f = build_case(w,k,connected)
    f = rename(n, f, seed)
    h = check_graph(n,f,k,w,connected)
    result = solver.solve(n, f)
    v = result.get('work', result)
    assert result['status']=='UNSAT' and result['key'] is None
    if engine=='Rewrite':
        assert result['merges']==(3*k if w==4 else 0)
    full = w*k>=10 and not (engine=='Rewrite' and w==4)
    q = 1 << k
    nodes = 2*q-1 if full else None
    if full:
        assert (v['nodes'],v['splits'],v['max_depth'])==(nodes,q-1,k), (w,k,seed,result)
        possible = [(1,0),(0,3)] if connected else [(0,0)]
        assert (v['failed_trials'],v['common_units']) in possible
        for key in ['single_repairs','block_repairs','guarded_repairs','proof_checks',
                    'separator_choices','algebra_units','algebra_conflicts','proof_splits']:
            assert v[key]==0, (key,w,k,seed,result)
        if engine!='Unified':
            assert v['failed_nodes']==nodes
        if not seed:
            probes = (10*q + 4 if engine=='Unified' else 4*q + 16)
            if w==7:
                probes += 96
            assert v['probes']==probes+2*int(connected), (probes,w,k,seed,result)
            assert v['signed_links']==(6*k if w==4 else 36)
    else:
        assert v['splits']==0 and v['nodes']<=1, result
    return dict(engine=engine,block=w,k=k,connected=int(connected),seed=seed,
                n=n,m=len(f),h=h,status=result['status'],merges=result.get('merges',0),
                predicted_nodes=nodes,**{key:v[key] for key in (
                    'nodes','splits','max_depth','probes','signed_links','reductions',
                    'failed_trials','common_units','proof_checks','separator_choices')})


def run(solver, engine):
    data = []
    for w, connected in itertools.product([4,7], [False,True]):
        for k in range(1,17):
            data.append(check_one(solver,engine,w,k,connected,0))
        for k, seed in itertools.product([3,6,9],[1,2,3,4,5,6]):
            data.append(check_one(solver,engine,w,k,connected,seed))
        print(engine,w,connected,'passed',len(data), 'cumulative cases',flush=True)
    return data

def verify_csv(name,records):
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    path=HERE/name
    if path.exists():
        if path.read_text()!=out.getvalue():
            raise ValueError('Data mismatch: '+path.name)
        print('Verified',name,flush=True)
    else:
        path.write_text(out.getvalue())
        print('Recorded',name,flush=True)


def main():
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repo",type=Path,help="trusted pnp-lab checkout")
    cli.add_argument("engine",choices=["Unified","Native","Rewrite"])
    args=cli.parse_args()
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        stage(args.repo.resolve(),root)
        solver=build(root,args.engine)
        verify_csv(args.engine+'.csv',run(solver,args.engine))


if __name__=='__main__':
    main()
