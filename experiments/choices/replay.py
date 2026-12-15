"""Reproduce the deterministic files in a temporary directory. No network used."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import argparse,subprocess,sys
from study import growing
from choices import dimacs
from faces import build

root=Path(__file__).resolve().parent


def examples():
    for k in (2,10):
        for no in (0,1):
            n,f=growing(k,no)
            yield f"rank-{k}-{'no' if no else 'yes'}.cnf",dimacs(n,f)
    n,f,*_=build(3,[(1,2,3),(-1,-2,-3)],2)
    yield 'two-by-two.cnf',dimacs(n,f)


def run(*args):
    subprocess.run([sys.executable,"-B","-S",*args],cwd=root,check=True)


if __name__=='__main__':
    if not __debug__:sys.exit("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",type=Path,help="pnp-lab at a0ae5e7. Needs C++17 and Linux/WSL.")
    args=parser.parse_args()
    extra=[]
    if args.repo:
        repo=args.repo.resolve()
        for line in (root/'data/provenance.txt').read_text().splitlines()[1:]:
            h,file=line.split('  ')
            assert sha256((repo/file).read_bytes()).hexdigest()==h,file
        extra=['--repo',repo]
    for file,raw in examples():
        assert (root/'examples'/file).read_bytes()==raw,file
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        run('study.py','--out',d,*extra)
        run('faces.py','--out',d,*extra)
        if extra:
            run('packing.py',*extra,'--new','--file',d/'packings.csv')
            run('followup.py',*extra,'--out',d,'--data',d)
        wanted={'small.json','growing.csv','faces.csv'}
        if extra:
            wanted|={'packings.csv','archive.csv','provenance.txt','followup.csv','unified.csv'}
        assert wanted=={p.name for p in d.iterdir()}
        for name in sorted(wanted):
            assert (d/name).read_bytes()==(root/'data'/name).read_bytes(),name
        print('Matched all',len(wanted),'requested result files and 5 examples byte for byte.')
