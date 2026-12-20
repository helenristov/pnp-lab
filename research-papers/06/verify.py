"""Replay the evidence offline or rebuild the Paper 03 binaries in a temporary tree."""
import argparse
import collections
import csv
import hashlib
import json
import random
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HOME=Path(__file__).resolve().parent
CHECKS=HOME/'checks'
DATA=HOME/'results'


def run(script,*args):
    cmd=[sys.executable,'-B',str(CHECKS/script),*map(str,args)]
    subprocess.run(cmd,check=True)


def readcsv(folder,stem):
    with (folder/(stem+'.csv')).open(newline='') as fp:
        return list(csv.DictReader(fp))


def evidence(folder):
    cases=json.loads((CHECKS/'cases.json').read_text())
    assert len(cases)==164 and sum(1<<r['n'] for r in cases)==48106
    assert collections.Counter(x['panel'] for x in cases)==dict(prior=12,target=16,guard=8,panel=128)
    # Check the frozen, unfiltered comparison panel, generated with CPython 3.12.
    rng=random.Random(20261219)
    draws=[]
    for m in (20,26,32,40):
        for j in range(32):
            clauses=[]
            while len(clauses)<m:
                positions=sorted(rng.sample(range(1,9),3))
                row=[v if rng.getrandbits(1) else -v for v in positions]
                if row not in clauses:
                    clauses.append(row)
            draws.append(dict(panel='panel',id=f'P{m}-{j+1:02}',n=8,clauses=clauses))
    if sys.version_info[:2]==(3,12) and sys.implementation.name=='cpython':
        assert draws==[c for c in cases if c['panel']=='panel']
    r,a,i,g=[readcsv(folder,stem) for stem in ('runs','attempts','images','guards')]
    assert (len(r),len(a),len(i),len(g))==(656,209,1790,42)
    assert sum(x['status']=='SAT' for x in r)==536
    assert not any(x['panel']=='prior' for x in a)
    assert sum(x['kind']=='guarded' and int(x['guards'])>1 for x in a)==11
    assert sum(x['outcome']=='accepted' and x['proof_checks']=='0' for x in a)==51
    assert sum(x['kind']=='guarded' and x['panel']=='panel' for x in a)==0
    assert sum(x['kind']=='guarded' and x['panel']=='guard' for x in a)==25
    assert sum(x['outcome']=='accepted' for x in a)==152
    assert sum(int(x['discarded'])>0 for x in a)==132
    assert len({x['id'] for x in a if x['kind']})==35
    def primary(rows):
        return [x for x in rows if x['engine'] in ('Unified','Native')]
    def unique(rows):
        return len({(x['id'],x['original'],x['image']) for x in rows})
    assert unique(i)==unique(primary(i))==528
    assert len(primary(i))==921 and len(primary(a))==105
    assert sum(bool(x['kind']) for x in primary(a))==77
    assert sum(int(x['discarded'])>0 for x in primary(a))==67
    assert sum(x['outcome']=='accepted' and x['proof_checks']=='0' for x in primary(a))==26
    assert sum(x['kind']=='guarded' for x in primary(i))==518
    assert len(primary(g))==22 and sum(min(int(x['zero']),int(x['one']))>0 for x in primary(g))==19
    for subset in (i,primary(i)):
        k=67 if subset is i else 35
        assert len({(x['id'],x['engine'],x['step'],x['leaf']) for x in subset if x['kind']=='guarded'})==k
    for engine in ('Unified','Native'):
        part=[x for x in a if x['engine']==engine and x['id']=='U-three']
        assert [(x['kind'] or x['outcome'],x['models_before'],x['models_after']) for x in part]==[
            ('guarded','390','258'),('single','258','202'),('declined','202','202')]
        images=[x for x in i if x['id']=='U-three' and x['engine']==engine and x['step']=='1']
        assert collections.Counter(x['action'] for x in images)==dict(single=10,overwrite=40,flip=82)
        assert len({x['image'] for x in images})==112
        assert {x['original'] for x in images if x['image']=='000111100001'}=={'000111100011','100111100011'}
    print('PASS: case counts, guarded coverage and worked examples',flush=True)


def main():
    if not __debug__ or sys.version_info<(3,10):
        raise SystemExit('Use Python 3.10+ without -O or -OO')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,help='trusted pnp-lab checkout for full rebuild')
    args=p.parse_args()
    hashes=HOME/'SHA256SUMS'
    if hashes.is_file():
        for line in hashes.read_text().splitlines():
            h,path=line.split('  ',1)
            if hashlib.sha256((HOME/path).read_bytes()).hexdigest()!=h:
                raise ValueError('Checksum mismatch: '+path)
        print('Verified SHA256SUMS',flush=True)
    with tempfile.TemporaryDirectory(prefix='check06-') as d:
        dest=Path(d)
        if args.repo:
            run('record.py','--repo',args.repo.resolve(),'--output',dest)
        else:
            for file in ('plain.json','traces.json'):
                shutil.copyfile(DATA/file,dest/file)
            print('Offline replay of the supplied records. No solver was built.',flush=True)
        run('audit.py',dest)
        run('second.py',dest/'traces.json')
        run('controls.py',dest/'traces.json')
        evidence(dest)
        for filename in ('plain.json','traces.json','attempts.csv','runs.csv','guards.csv','images.csv','summary.csv'):
            if (dest/filename).read_bytes()!=(DATA/filename).read_bytes():
                raise ValueError('Different evidence: '+filename)
        print('PASS: every supplied result file reproduced' if args.repo else 'PASS: reproduced all five CSV files from the supplied data')


if __name__=='__main__':
    main()
