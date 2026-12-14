"""Import the complete SATLIB UF50 and UUF50 collections and build two separate controls."""
import argparse, csv, gzip, hashlib, itertools, json, random, tarfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
URL='https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/'
ARCHIVES={'uf50-218':'a40862e52dfdce78620b037254579a02dbda8182d2879433658a4c15cb00327c',
          'uuf50-218':'24cc9f492673e0f975fecc56b3a4d8ac21c385cc46205d83b7491a787f43e13d'}
SEED=502186014
def save_csv(p,rows):
    with p.open('w',encoding='utf8',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def csv_rows(p):
    with p.open(encoding='utf8',newline='') as file:return list(csv.DictReader(file))
def canonical(n,f):
    return (f'p cnf {n} {len(f)}\n'+''.join(' '.join(map(str,row))+' 0\n' for row in f)).encode('ascii')
def digest(b):return hashlib.sha256(b).hexdigest()
def holds(f,key,n):
    return isinstance(key,str) and len(key)==n and set(key)<={'0','1'} and all(
        any((key[abs(k)-1]=='1')==(k>0) for k in c) for c in f)
def inputs(directory=DATA):
    with gzip.open(directory/'inputs.jsonl.gz','rt') as src:
        for line in src:
            tag,group,n,f=json.loads(line)
            yield tag,group,n,[tuple(c) for c in f]
def read_archives(folder):
    for stem,h in ARCHIVES.items():
        name=stem+'.tar.gz'
        p=folder/name
        if not p.exists():
            from urllib.request import urlopen
            folder.mkdir(parents=True,exist_ok=True)
            with urlopen(URL+name,timeout=60) as res:body=res.read()
            assert digest(body)==h
            p.write_bytes(body)
        assert digest(p.read_bytes())==h
        with tarfile.open(p,'r:gz') as archive:
            members=[m for m in archive if m.isfile() and m.name.endswith('.cnf')]
            assert len(members)==1000
            for m in sorted(members,key=lambda t:t.name):
                text=archive.extractfile(m).read().decode('ascii').split('%')[0]
                rows=[s.split() for s in text.splitlines() if s.strip() and not s.lstrip().startswith('c')]
                assert rows.pop(0)==['p','cnf','50','218'] and len(rows)==218
                assert all(r[-1]=='0' for r in rows)
                f=[tuple(map(int,r[:-1])) for r in rows]
                yield Path(m.name).stem,'SATLIB',50,f
def graph(n,rng):
    # A cycle plus a disjoint matching avoids disconnected graphs and repeated edges.
    v=2*n//3
    cycle=[(j,(j+1)%v) for j in range(v)]
    a=list(range(v))
    while True:
        rng.shuffle(a)
        pairs=list(zip(a[::2],a[1::2]))
        if all(abs(x-y) not in (1,v-1) for x,y in pairs):break
    edges=cycle+pairs
    rng.shuffle(edges)
    return [[i for i,e in enumerate(edges,1) if x in e] for x in range(v)]
def parity(g,charge,rng):
    clauses=[]
    for support,bit in zip(g,charge,strict=True):
        for b in itertools.product((0,1),repeat=3):
            if sum(b)%2!=bit:
                row=[-v if a else v for a,v in zip(b,support)]
                rng.shuffle(row)
                clauses.append(tuple(row))
    rng.shuffle(clauses)
    return clauses
def controls():
    rng=random.Random(SEED)
    for n in (24,36,48,60):
        for i in range(10):
            g=graph(n,rng)
            b=[rng.randrange(2) for _ in g]
            b[0]^=sum(b)%2
            for parity_bit in (0,1):
                b[0]^=parity_bit
                yield f'xor-{n}-{i:02}-{parity_bit}','Parity',n,parity(g,b,rng)
        for i in range(20):
            g=graph(n,rng)
            b=[rng.randrange(2) for _ in g]
            b[0]^=sum(b)%2
            f=parity(g,b,rng)
            for _ in range(7*n//4):
                f.append(tuple(rng.choice((-1,1))*v for v in rng.sample(range(1,n+1),3)))
            rng.shuffle(f)
            yield f'mix-{n}-{i:02}','Mixed',n,f
def make(folder,directory):
    directory.mkdir(parents=True,exist_ok=True)
    rows=[]
    with gzip.open(directory/'inputs.jsonl.gz','wt',encoding='ascii') as fh:
        for tag,family,n,f in itertools.chain(read_archives(folder),controls()):
            assert all(len(c)==len(set(map(abs,c)))==3 and all(1<=abs(x)<=n for x in c) for c in f)
            rows.append(dict(case=tag,family=family,n=n,m=len(f),cnf_sha256=digest(canonical(n,f))))
            fh.write(json.dumps((tag,family,n,f),separators=(',',':'))+'\n')
    assert len(rows)==len(set(x['case'] for x in rows))==len(set(x['cnf_sha256'] for x in rows))==2160
    save_csv(directory/'manifest.csv',rows)
    print('Wrote',len(rows),'inputs to',directory)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archives',type=Path,default=Path('archives'))
    parser.add_argument('--rebuild',type=Path,help='New folder for a fresh copy from SATLIB')
    parser.add_argument('--dimacs',type=Path,help='New folder for the 2160 DIMACS files')
    args=parser.parse_args()
    if args.rebuild:
        args.rebuild.mkdir(exist_ok=False)
        make(args.archives,args.rebuild)
    if args.dimacs:
        args.dimacs.mkdir(exist_ok=False)
        for tag,_,n,f in inputs(args.rebuild or DATA):
            (args.dimacs/(tag+'.cnf')).write_bytes(canonical(n,f))
    if not args.rebuild and not args.dimacs:parser.print_help()
