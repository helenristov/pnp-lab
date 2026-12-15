"""Reproduce the paired comparison to the archived benchmark and Note 15."""
import csv,gzip,json,sys,argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from solver import solve
from cnf import satisfies,dimacs,read
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent/'repetition'))
import fixtures,fold

PIN='a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306'
CHECK={'inputs.jsonl.gz':'759621ed9067ec3bf0ea660696a374d7af9465a4977d2d4e88e3dca02f2be860',
       'labels.csv':'52ade7b6ab8982f80fa42cf998be3210b420fff437318df281dd403abf4f9b0c'}

def past():
    for prefix in ('cross','linked','cycle'):
        for p in sorted((ROOT/'examples').glob(prefix+'-*.cnf')):
            yield p.stem,prefix,*read(p),'SAT' if p.stem.split('-')[-1] in ('sat','yes') else 'UNSAT'
    for name,b,h,yes,seed in fixtures.early():
        yield name,'early',*fixtures.scrambled(*fixtures.grid(b,lambda *_:h),seed),'SAT' if yes else 'UNSAT'


def cases(repo):
    base=repo/'benchmarks/data'
    for name,expected in CHECK.items():
        assert sha256((base/name).read_bytes()).hexdigest()==expected
    with (base/'labels.csv').open(newline='') as f:
        truth={r['case']:r['expected'] for r in csv.DictReader(f)}
    with gzip.open(base/'inputs.jsonl.gz','rt') as f:
        for name,fam,n,g in map(json.loads,f):
            yield name,fam,n,g,truth[name]


def compare(source,target):
    counts=Counter()
    with target.open('w',newline='') as out:
        for j,(name,fam,n,f,label) in enumerate(source):
            b=fold.solve(n,f)
            a=solve(n,f)
            for d in (a,b):
                assert d['status'] in (label,'OUTSIDE')
                if d['status']=='SAT':
                    assert len(d['key'])==n and satisfies(f,[0]+list(map(int,d['key'])))
            row=dict(case=name,family=fam,expected=label,sha256=sha256(dimacs(n,f)).hexdigest(),
                     note15=b['status'],**a)
            counts[fam,b['status'],a['status']]+=1
            if not j:
                dest=csv.DictWriter(out,fieldnames=row,lineterminator='\n')
                dest.writeheader()
            dest.writerow(row)
    print(target.name,sum(counts.values()),counts,flush=True)


def run(out,repo=None):
    compare(past(),out/'past.csv')
    if repo is not None:compare(cases(repo),out/'archive.csv')


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--repo',type=Path)
    cli.add_argument('--out',type=Path,default=Path('rerun'))
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    run(a.out,a.repo)
