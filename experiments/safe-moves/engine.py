"""Reproducible input reading and execution of the unlabelled C++ rewrite tool."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os,sys,subprocess,json,gzip,csv,io
from cnf import dimacs,validate
ROOT=Path(__file__).resolve().parent
REF=ROOT.parents[1]
TABLES=ROOT.parent/'interfaces'
sys.path.insert(1, str(TABLES))
from solver import schedule,eliminate

def archive():
    files=REF/'benchmarks/data'
    labels=files/'labels.csv'
    src=files/'inputs.jsonl.gz'
    old=TABLES/'data/classification.csv'
    for p,digest in [(old,'ed428b07b75974966857bbb80653ef9e739b6afc17e1579770efe49e846bb81b'),
                     (src,'759621ed9067ec3bf0ea660696a374d7af9465a4977d2d4e88e3dca02f2be860'),
                     (labels,'52ade7b6ab8982f80fa42cf998be3210b420fff437318df281dd403abf4f9b0c')]:
        assert sha256(p.read_bytes()).hexdigest()==digest
    with labels.open() as stream:
        lab={a['case']:a['expected'] for a in csv.DictReader(stream)}
    with old.open() as stream:
        before={a['case']:a['verdict'] for a in csv.DictReader(stream)}
    with gzip.open(src,'rt') as stream:
        for name,family,n,f in map(json.loads,stream):
            yield name,family,n,[tuple(c) for c in f],lab[name],before[name]


def compile_tool(dest):
    dest=dest.resolve()
    subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-Wall','-Wextra',
                    str(ROOT/'rewrite.cpp'),'-o',str(dest)],check=True)
    return dest


def generate(exe,inputs,stage,jobs=1):
    # Each worker is an independent process. Only DIMACS text goes to it.
    def chunk(seq):
        raw=b''.join(dimacs(n,f) for n,f in seq)
        rows=subprocess.run([str(exe),str(stage)],input=raw,stdout=subprocess.PIPE,check=True)
        return list(map(json.loads,rows.stdout.splitlines()))
    cases=list(inputs)
    for n,f in cases:validate(n,f)
    with ThreadPoolExecutor(max_workers=jobs) as workers:
        rows=list(workers.map(chunk,[cases[i::jobs] for i in range(jobs)]))
    return [rows[i%jobs][i//jobs] for i in range(len(cases))]


def write_records(path,records):
    with path.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',mtime=0,fileobj=raw) as out:
        for r in records:out.write((json.dumps(r,separators=(',',':'))+'\n').encode())


def read_records(path):
    with gzip.open(path,'rt') as f:yield from map(json.loads,f)


def save(path,rows):
    with path.open('w',newline='') as stream:
        for i,row in enumerate(rows):
            if i==0:
                tab=csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
                tab.writeheader()
            tab.writerow(row)


def raw_run(exe,folder,jobs,levels):
    from collections import Counter
    from time import monotonic
    suite=list(archive())
    for stage in levels:
        st=monotonic()
        logs=generate(exe,[(n,f) for _,_,n,f,_,_ in suite],stage,jobs)
        for info,rec in zip(suite,logs,strict=True):
            assert rec['status'] in (info[4],'OPEN')
        write_records(folder/f'proofs{stage}.jsonl.gz',logs)
        print('stage',stage,Counter(r['status'] for r in logs),'moved',sum(bool(x['steps']) for x in logs),
              'propagation calls',sum(r['propagations'] for r in logs),'seconds',round(monotonic()-st,2),flush=True)


if __name__=='__main__':
    from tempfile import TemporaryDirectory
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    p.add_argument('--jobs',type=int,default=3)
    p.add_argument('--stages',type=int,nargs='+',default=[0,1,2,3,4])
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:raw_run(compile_tool(Path(tmp)/'rewrite'),a.out,a.jobs,a.stages)
