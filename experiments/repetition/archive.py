"""Archived input analysis. A separate exact width implementation uses bit sets."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from collections import Counter
import argparse,csv,gzip,json
from blocks import graph
from fold import contract,solve
from cnf import satisfies

PIN='a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306'
DIGEST={'inputs.jsonl.gz':'759621ed9067ec3bf0ea660696a374d7af9465a4977d2d4e88e3dca02f2be860',
        'labels.csv':'52ade7b6ab8982f80fa42cf998be3210b420fff437318df281dd403abf4f9b0c'}


def bs(mask):
    while mask:
        x=mask&-mask
        yield x
        mask-=x


def exact_smallest(rows):
    # At each step remove the smallest component obtainable by deleting
    # any 0, 1 or 2 vertices. The diamond proof implies exact optimality.
    g=graph(rows)
    live=sum(1<<v for v in g)
    adj={1<<v:sum(1<<t for t in a) for v,a in g.items()}
    residue={sum(1<<abs(x) for x in row) for row in rows if len(row)>2}
    k=0
    sizes=[]
    while residue:
        best=live
        size=live.bit_count()
        for d in range(3):
            for z in combinations(bs(live),d):
                allowed=live^sum(z)
                unseen=allowed
                while unseen:
                    first=unseen&-unseen
                    c=first
                    front=first
                    while front and c!=unseen:
                        v=front&-front
                        more=adj[v]&unseen&~c
                        c|=more
                        front=(front^v)|more
                    if c.bit_count()<size:
                        size=c.bit_count()
                        best=c
                    unseen^=c
                if size==1:
                    break
            if size==1:
                break
        assert best and size==best.bit_count()
        k=max(k,size)
        sizes.append(size)
        near=0
        for x in bs(best):
            near|=adj[x]
        near&=~best
        assert near.bit_count()<=2
        for x in bs(near):
            adj[x]=(adj[x]|near)&~(best|x)
        live^=best
        residue={r for r in residue if not r&best}
    return k,sizes


def run(repo,out):
    data=repo/'benchmarks/data'
    for name,expected in DIGEST.items():
        assert sha256((data/name).read_bytes()).hexdigest()==expected
    with (data/'labels.csv').open(newline='') as f:
        labels={r['case']:r['expected'] for r in csv.DictReader(f)}
    count=Counter()
    with gzip.open(data/'inputs.jsonl.gz','rt') as source,(out/'archive.csv').open('w',newline='') as dest:
        for j,(cid,family,n,f) in enumerate(map(json.loads,source)):
            a=solve(n,f)
            opt,order=exact_smallest(contract(f)[0])
            assert (opt>a['cap'])==(a['status']=='OUTSIDE')
            assert a['status'] in (labels[cid],'OUTSIDE')
            if a['key']:
                assert satisfies(f,[0]+list(map(int,a['key'])))
            row=dict(case=cid,family=family,expected=labels[cid],optimum=opt,
                     order=' '.join(map(str,order)),**a)
            count[family,a['status'],opt]+=1
            if j==0:
                tab=csv.DictWriter(dest,fieldnames=list(row),lineterminator='\n')
                tab.writeheader()
            tab.writerow(row)
            if j%500==0:
                print(j,flush=True)
    assert j==2159
    print(count)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--repo',type=Path,required=True)
    cli.add_argument('--out',type=Path,default=Path('rerun'))
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    run(a.repo,a.out)
