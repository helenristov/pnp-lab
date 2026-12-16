"""Recreate the 328 Note 17 trials with Python's standard library."""
from random import Random
from pathlib import Path
from hashlib import sha256
import csv, json, gzip, io
HOME=Path(__file__).resolve().parent
DATA=HOME / 'results'
def instances():
    for n in (32,50,64,80,96,112,128,160,192,224,256):
        for rep in range(40 if n<=128 else 12):
            seed=17000000+100*n+rep
            r=Random(seed)
            f=[tuple(v*r.choice((1,-1)) for v in r.sample(range(1,n+1),3))
               for _ in range((426*n+50)//100)]
            yield seed,n,f
def dimacs(n,f):
    return (f"p cnf {n} {len(f)}\n"+''.join(' '.join(map(str,c))+' 0\n' for c in f)).encode()
def save(p,rows):
    with open(p,'w',newline='') as s:
        w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader(); w.writerows(rows)
def zipped(p,items):
    with open(p,'wb') as out, gzip.GzipFile(filename='',mode='wb',mtime=0,fileobj=out,compresslevel=6) as z:
        for it in items: z.write(it+b'\n')
def unpack(p):
    with gzip.open(p,'rb') as z: yield from z
def reading(p):
    with open(p) as s: yield from csv.DictReader(s)
def digest(n,f):return sha256(dimacs(n,f)).hexdigest()
