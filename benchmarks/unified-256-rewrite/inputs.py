"""Read the complete official AIM archive. Normalization preserves every model."""
import hashlib,tarfile,csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'solver'))
import locklab
ARCHIVE_SHA='7e4e0076fdd840ed7bcc80c475509ed7726608b010cd3f181d503fe337473c85'
URL='https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/DIMACS/AIM/aim.tar.gz'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(out=None):
    archive=ROOT/'data/aim.tar.gz'
    if sha(archive.read_bytes())!=ARCHIVE_SHA:raise ValueError('Archive changed')
    cases={}
    manifest=[]
    with tarfile.open(archive) as t:
        for m in sorted(t.getmembers(),key=lambda m:m.name):
            if not m.isfile() or not m.name.endswith('.cnf'):continue
            raw=t.extractfile(m).read()
            n,original=locklab.parse(raw.decode('ascii'))
            ident=Path(m.name).stem
            label='SAT' if '-yes1-' in ident else 'UNSAT'
            if n not in (50,100,200):raise ValueError('Unexpected n')
            formula=[];tautologies=duplicate_literals=0
            for clause in original:
                if any(-x in clause for x in clause):tautologies+=1;continue
                row=tuple(dict.fromkeys(clause))
                duplicate_literals+=len(clause)-len(row)
                if not 1<=len(row)<=3 or any(not 1<=abs(v)<=n for v in row):raise ValueError('Bad clause')
                formula.append(row)
            if ident in cases:raise ValueError('Duplicate ID')
            ratio=ident.split('-')[2].replace('_','.')
            if int(n*float(ratio))!=len(original):raise ValueError('Size mismatch')
            cases[ident]=(n,formula,original,label)
            manifest.append(dict(id=ident,n=n,ratio=ratio,original_clauses=len(original),normalized_clauses=len(formula),expected=label,
                                 removed_tautologies=tautologies,merged_literals=duplicate_literals,member=m.name,raw_sha256=sha(raw),
                                 normalized_sha256=sha(json.dumps(formula,separators=(',',':')).encode())))
    if len(cases)!=72 or any(sum(v[0]==n for v in cases.values())!=24 for n in (50,100,200)):raise ValueError('Incomplete set')
    if sum(v[3]=='SAT' for v in cases.values())!=48:raise ValueError('Labels')
    if out:
        out.mkdir(parents=True,exist_ok=True)
        with (out/'manifest.csv').open('w',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=manifest[0].keys());w.writeheader();w.writerows(manifest)
    return cases

def check_key(n,original,key):
    if len(key)!=n or set(key)-set('01'):raise ValueError('Malformed key')
    ones={v if b=='1' else -v for v,b in enumerate(key,1)}
    if any(ones.isdisjoint(c) for c in original):raise ValueError('Rejected key')

