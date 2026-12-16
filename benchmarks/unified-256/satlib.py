"""Read the ten complete UF/UUF archives in-place, without unpacking paths."""
import csv, hashlib, re, tarfile
from pathlib import Path
from urllib.request import urlopen
from locklab import parse
ROOT = 'https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/'
SIZES = {150:645, 175:753, 200:860, 225:960, 250:1065}

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def load(folder, out):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    instances, manifest, hashes = {}, [], set()
    for line in Path(__file__).with_name('sources.sha256').read_text().splitlines():
        sha,name=line.split()
        path=folder/name
        if not path.exists():
            with urlopen(ROOT+name,timeout=90) as fp:
                buf=fp.read()
            if digest(buf)!=sha: raise ValueError('Checksum mismatch '+name)
            path.write_bytes(buf)
        if digest(path.read_bytes())!=sha: raise ValueError('Checksum mismatch '+name)
        stem=name.split('-')[0]
        label='UNSAT' if stem.startswith('uuf') else 'SAT'
        indices=set()
        with tarfile.open(path) as t:
            for m in sorted(t.getmembers(),key=lambda m:m.name):
                if not m.isfile() or not m.name.endswith('.cnf'): continue
                idx=int(re.search(r'-(\d+)\.cnf$',m.name)[1])
                identity=f'{stem}-{idx:03}'
                blob=t.extractfile(m).read()
                n,f=parse(blob.decode('ascii'))
                if (n!=int(stem.split('uf')[1]) or len(f)!=SIZES[n] or
                    not all(len(c)==len(set(map(abs,c)))==3 and all(0<abs(x)<=n for x in c) for c in f)):
                    raise ValueError('Unexpected formula '+m.name)
                f_hash=digest(repr(f).encode('ascii'))
                if identity in instances or f_hash in hashes:
                    raise ValueError('Duplicate case or formula '+identity)
                indices.add(idx)
                hashes.add(f_hash)
                instances[identity]=(n,f,label)
                manifest.append([identity,n,len(f),label,name,m.name,digest(blob),f_hash])
        if indices!=set(range(1,100 if stem=='uuf200' else 101)):
            raise ValueError('Unexpected file list in '+name)
    if len(instances)!=999: raise ValueError('Expected all 999 formulas')
    with (out/'manifest.csv').open('w',newline='') as fp:
        csv.writer(fp).writerows([['id','n','clauses','expected','archive','member','raw_sha256','ordered_tuples_sha256']]+sorted(manifest))
    return instances
