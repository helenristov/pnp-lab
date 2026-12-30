"""Generate and independently replay, or just replay, all SATLIB UNSAT certificates."""
import argparse, csv, io, os, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
from satlib import load, digest
from locklab import HOME

def compile_cpp(src,target):
    subprocess.run([os.environ.get('CXX','c++'), '-std=c++17','-O3','-march=native', HOME/src, '-o',target],check=True)

def encode(n,clauses):
    return (f'{n} {len(clauses)}\n'+''.join('%d %d %d\n'%tuple(c) for c in clauses)).encode('ascii')

def reject_corruption(check):
    # One example with every sign pattern forbidden. Both branches on 1
    # must be split again. Missing, extra and invalid branches must fail.
    from itertools import product
    f=list(product((1,-1),(2,-2),(3,-3)))
    good=bytes([1,2,0,0,2,0,0])
    formula=encode(3,f)
    subprocess.run([check],input=formula+good,stdout=subprocess.PIPE,check=True)
    bad=[formula+p for p in (b'',b'\0',bytes([1,0,0]),good[:-1],good+b'\0',
                            bytes([1,1,0,0,2,0,0]),bytes([1,4,0,0,2,0,0]))]
    bad.append(encode(3,f[1:])+good)
    for data in bad:
        status = subprocess.run([check],input=data,stdout=subprocess.PIPE).returncode
        if status == 0:
            raise ValueError('The checker accepted a negative control')
        if status != 3:
            raise RuntimeError(f'Control expected proof rejection (3), got {status}')
    print('Checker accepted the complete control and rejected eight invalid controls.',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generate',action='store_true',help='Make fresh certificates in an empty output location')
    parser.add_argument('--out',type=Path,default=HOME/'results')
    parser.add_argument('--archives',type=Path,default=HOME/'archives')
    parser.add_argument('--workers',type=int,default=8)
    opt=parser.parse_args()
    opt.out.mkdir(exist_ok=True,parents=True)
    dest=opt.out/'unsat.zip'
    index=opt.out/'proofs.csv'
    if opt.generate and (dest.exists() or index.exists()): raise ValueError('Choose a fresh proof output')
    with TemporaryDirectory() as td:
        root=Path(td)
        cases=load(opt.archives,root)
        jobs=sorted(k for k,(_,_,ans) in cases.items() if ans=='UNSAT')
        if len(jobs)!=499: raise ValueError('UNSAT count')
        check=root/'check'
        gen=root/'gen'
        compile_cpp('proof_check.cpp',check)
        reject_corruption(check)
        if opt.generate: compile_cpp('proof_gen.cpp',gen)
        summary=io.StringIO(newline='')
        w=csv.writer(summary,lineterminator='\n')
        w.writerow(['id','n','splits','conflict_leaves','max_depth','proof_bytes','sha256'])
        nodes=leaves=0
        with zipfile.ZipFile(dest,'x' if opt.generate else 'r') as z:
            if not opt.generate and sorted(z.namelist())!=[j+'.tree' for j in jobs]:
                raise ValueError('Incomplete or extraneous files')
            def work(k):
                n,f,_=cases[k]
                original=encode(n,f)
                if opt.generate:
                    proof=subprocess.check_output([gen],input=original)
                else:
                    proof=z.read(k+'.tree')
                v=subprocess.run([check],input=original+proof,stdout=subprocess.PIPE)
                if v.returncode: raise ValueError('Invalid certificate '+k)
                b,l,d=map(int,v.stdout.split())
                if l!=b+1 or b+l!=len(proof) or not (0<d<=n): raise ValueError('Bad tree structure')
                return k,n,proof,b,l,d
            with ThreadPoolExecutor(max_workers=opt.workers) as pool:
                for j,(k,n,proof,b,l,d) in enumerate(pool.map(work,jobs),1):
                    if opt.generate:
                        z.writestr(zipfile.ZipInfo(k+'.tree'),proof,compress_type=zipfile.ZIP_DEFLATED)
                    w.writerow([k,n,b,l,d,len(proof),digest(proof)])
                    nodes+=b; leaves+=l
                    if j%100==0: print(j,'trees checked',flush=True)
        if opt.generate: index.write_text(summary.getvalue())
        elif summary.getvalue()!=index.read_text(): raise ValueError('Proof index mismatch')
        print(len(jobs),'verified UNSAT,',nodes,'branch nodes,',leaves,'conflict leaves.',flush=True)

if __name__=='__main__':main()
