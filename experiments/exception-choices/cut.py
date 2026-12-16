"""A polynomial budget for discovering a union of affine pieces.
A failed cover is OPEN. No key, proof, previous label or certificate as input.
"""
from instances import *
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import subprocess as sp,os,sys

def run(out,jobs=4):
    with TemporaryDirectory() as td:
        exe=Path(td)/'frontier'
        sp.run([os.getenv('CXX','c++'),'-O3','-Wall','-Wextra','-std=c++17',str(HOME/'frontier.cpp'),'-o',str(exe)],check=True)
        def task(rec):
            seed,n,f=rec
            raw=dimacs(n,f);q=(8*len(raw)).bit_length()-1
            ans=sp.check_output([str(exe)],input=f"{q}\n".encode()+raw).strip()
            return f"{seed} {q} ".encode()+ans
        with ThreadPoolExecutor(jobs) as pool:
            zipped(out/'cuts.txt.gz',pool.map(task,instances()))
    c=[]
    for it in unpack(out/'cuts.txt.gz'):
        seed,q,status,visits,num,*cubes=it.split()
        c.append((int(seed),status,int(num)))
    print("Covers",sum(s==b'COVER' for _,s,_ in c),"max leaves",max(v for _,s,v in c if s==b'COVER'))
if __name__=='__main__':run(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
