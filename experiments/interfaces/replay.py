"""Replay all tables, checks and the archive classification without network access."""
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import csv,argparse
import guards,partial,strength,algebra,archive,study,audit,bounds,rigid,retry,exact,verify_rigid,unified,classify
from cnf import satisfies

ROOT=Path(__file__).resolve().parent

def check_times():
    items={name:(n,f,lab) for name,n,f,lab in unified.newer()}
    seen=set()
    orders=Counter()
    with (ROOT/'data/times.csv').open() as stream:
        for r in csv.DictReader(stream):
            n,f,label=items[r['case']]
            assert (int(r['n']),int(r['m']),r['status'])==(n,len(f),label)
            assert int(r['ns'])>0 and 1<=int(r['round'])<=7 and r['engine'] in ('tables','unified')
            assert r['order'] in ('1','2')
            rid=r['case'],r['round'],r['engine']
            assert rid not in seen
            seen.add(rid)
            orders[r['case'],r['round'],r['order']]+=1
            if label=='SAT':assert len(r['key'])==n and satisfies(f,[0]+list(map(int,r['key'])))
            else:assert not r['key']
    assert len(seen)==210 and set(orders.values())=={1}


def run(repo,quick):
    with TemporaryDirectory() as d:
        out=Path(d)
        ex=out/'examples'
        ex.mkdir()
        audit.test(out,ROOT/'examples')
        check_times()
        study.run(out,ex)
        archive.run(out,None if quick else repo)
        if not quick:
            algebra.run(out,repo)
            bounds.run(out,repo)
            rigid.run(out,repo)
            retry.run(out,repo)
            exact.run(out,repo)
            unified.run(out,repo)
            classify.run(out,repo)
            partial.run(out,repo)
            strength.run(out,repo)
            guards.run(out,repo)
            verify_rigid.run(out,repo)
        done=0
        for p in sorted(out.iterdir()):
            if p.is_file():
                assert p.read_bytes()==(ROOT/'data'/p.name).read_bytes(),p.name
                done+=1
        for p in sorted(ex.iterdir()):
            assert p.read_bytes()==(ROOT/'examples'/p.name).read_bytes(),p.name
            done+=1
        print('Reproduced',done,'files. Timing design, labels and recorded keys checked separately.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=ROOT.parents[1])
    p.add_argument('--quick',action='store_true')
    a=p.parse_args()
    run(a.repo,a.quick)
