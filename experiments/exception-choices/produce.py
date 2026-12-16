from instances import *
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp,os,sys
def make(out,jobs=3):
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as t:
        exe=Path(t)/"cover"
        sp.run([os.getenv("CXX","c++"),'-std=c++17','-O3','-Wall','-Wextra',str(HOME/'cover.cpp'),'-o',str(exe)],check=True)
        def work(row):
            seed,n,f=row
            result=sp.check_output([str(exe)],input=dimacs(n,f)).strip()
            if seed%100==0 or n>=224:print(seed,len(result),flush=True)
            return str(seed).encode()+b' '+result
        with ThreadPoolExecutor(jobs) as pool:
            zipped(out/'trees.txt.gz',pool.map(work,instances()))
if __name__=='__main__':make(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 3)
