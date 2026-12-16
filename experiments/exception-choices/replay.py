"""Run from a clean checkout. All inputs except the optional 2,160-case
archive are either in this folder or generated deterministically."""
import argparse,subprocess as sp,sys,json,hashlib,gzip,os
from instances import DATA,HOME,Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
def norm(p):
    if p.suffix=='.gz':return gzip.open(p,'rb').read()
    return p.read_bytes()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--full',action='store_true',help='also regenerate the exact covering trees, bounded cuts and controlled trials')
    p.add_argument('--repo',type=Path,help='optional pnp-lab checkout for the archive comparison, use with --full')
    p.add_argument('--jobs',type=int,default=3)
    a=p.parse_args()
    if a.jobs<=0 or (a.repo and not a.full):p.error('Use positive jobs and pass --full with --repo')
    if hashlib.sha256((DATA/'note17-budget.csv').read_bytes()).hexdigest()!='2d6b1e306832a4428667002e8dbce628748344447b81878803640945b31bf261':
        raise RuntimeError('Baseline differs from Note 17')
    with TemporaryDirectory() as td:
        dest=Path(td)
        def call(s,*extra):
            sp.run([sys.executable,'-B',str(HOME/(s+'.py')),str(dest),*map(str,extra)],check=True)
        def controls():
            if a.full:
                call('stress')
                call('controls',*([a.repo.resolve()] if a.repo else []))
        with ThreadPoolExecutor(1) as pool:
            back=pool.submit(controls)
            if a.full:
                call('produce',a.jobs);call('cut',a.jobs)
            else:
                for f in ('trees.txt.gz','cuts.txt.gz'):(dest/f).write_bytes((DATA/f).read_bytes())
            call('verify',a.jobs);call('analysis');call('reduce');call('example');call('audit')
            back.result()
        new={p.name for p in dest.iterdir()}
        expect={p.name for p in DATA.iterdir() if p.name!='note17-budget.csv'}
        if not a.repo:expect.discard('archive.csv')
        if not a.full:expect={f for f in expect if f not in ('controls.csv','random-two.csv','leakage.csv') and not f.startswith('trial-')}
        if new!=expect:raise RuntimeError('Unexpected outputs '+str(new^expect))
        for f in sorted(new):
            if norm(dest/f)!=norm(DATA/f):raise RuntimeError('Mismatch '+f)
        print('Matched',len(new),'output files (gzip compared after decompression).')
if __name__=='__main__':main()
