"""Fully offline deterministic replay. No writes to the shipped data."""
import tempfile,argparse
import engine,analyse,growth,diagnose,budget,example,demo,audit,odd
from engine import ROOT,Path,gzip


def run(jobs,quick):
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        exe=engine.compile_tool(root/'rewrite')
        out=root/'data'
        out.mkdir()
        ex=root/'examples'
        audit.test(exe,ROOT/'examples')
        if quick:
            odd.audit()
            demo.build(ROOT/'examples',root/'LockLab-121.html')
        else:
            engine.raw_run(exe,out,jobs,range(5))
            analyse.run(out,scalar=True)
            growth.run(exe,out,jobs)
            diagnose.run(out)
            budget.run(out,jobs)
            odd.run(out)
            example.run(out,ex)
            demo.build(ex,root/'LockLab-121.html')
        paths=[root/'LockLab-121.html']+sorted(out.glob('*'))+sorted(ex.glob('*'))
        for p in paths:
            q=ROOT/p.relative_to(root)
            if p.suffix=='.gz':assert gzip.decompress(p.read_bytes())==gzip.decompress(q.read_bytes()),p
            else:assert p.read_bytes()==q.read_bytes(),p
        if not quick:
            for name in ['data','examples']:
                assert {x.name for x in (ROOT/name).iterdir()}=={x.name for x in (root/name).iterdir()}
        print('Verified',len(paths),'regenerated files',flush=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--jobs',type=int,default=3)
    p.add_argument('--quick',action='store_true')
    a=p.parse_args()
    run(a.jobs,a.quick)
