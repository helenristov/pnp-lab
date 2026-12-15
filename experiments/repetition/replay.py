"""Reproduce every deterministic table, the sample CNFs and a trace."""
import csv,sys,subprocess,json,argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import median
from itertools import groupby
from hashlib import sha256
from fixtures import grid,scrambled,pair
from timing import bigger
from cnf import dimacs

ROOT=Path(__file__).resolve().parent


def check_times():
    # Check the input digests and the recorded run design, never wall-time equality.
    with (ROOT/'data/timing.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==48
    for (k,b,status),g in groupby(rows,key=lambda r:(int(r['k']),int(r['b']),r['status'])):
        records=list(g)
        assert len(records)==12
        h=bigger() if k==12 else pair()[int(status=='SAT')]
        n,f=scrambled(*grid(b,lambda *_:h),150000+100*b)
        digest=sha256(dimacs(n,f)).hexdigest()
        assert all(x['digest']==digest and int(x['ns'])>0 for x in records)
        for run in range(1,7):
            assert [int(r['cache']) for r in records if int(r['round'])==run]==([0,1] if run%2 else [1,0])
        med=[round(median(int(r['ns'])/1e6 for r in records if int(r['cache'])==c),3) for c in (0,1)]
        print('Recorded median ms off/on',k,b,status,*med,flush=True)


def run(*args):
    subprocess.run([sys.executable,'-B','-S',*args],cwd=ROOT,check=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--repo',type=Path,help='Local pnp-lab checkout for the 2160 archived cases')
    a=cli.parse_args()
    check_times()
    with TemporaryDirectory() as temp:
        work=Path(temp)
        data=work/'data'
        examples=work/'examples'
        run('study.py','--out',data,'--examples',examples)
        run('audit_graph.py','--out',data)
        run('audit_traces.py','--out',data)
        if a.repo:
            run('archive.py','--out',data,'--repo',a.repo.resolve())
        paths=sorted(f.relative_to(work) for f in work.rglob('*') if f.is_file())
        assert len(paths)==14+int(bool(a.repo)),paths
        for x in paths:
            assert (ROOT/x).read_bytes()==(work/x).read_bytes(),x
        print('Byte-identical output for all',len(paths),'requested deterministic files.')
        print('Re-measure wall times separately with timing.py.')
