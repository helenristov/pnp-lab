"""Reproduce Note 22 in temporary storage and compare every output."""
import argparse,sys,tempfile,gzip,hashlib,subprocess
from pathlib import Path
from data import ROOT,unpack
def compare(q,ref=ROOT/'results'):
    files=lambda p:{f.relative_to(p) for f in p.rglob('*') if f.is_file()}
    left,right=files(q),files(ref)
    assert left==right,left.symmetric_difference(right)
    for name in sorted(left):
        def plain(p):
            a=p.read_bytes()
            return gzip.decompress(a) if p.suffix=='.gz' else a
        assert plain(q/name)==plain(ref/name),name
    print('Identical research outputs after decompressing gzip files',len(left))
def quick():
    import verify,upper,solve,cube
    for t in verify.unit()+verify.example():print(t)
    assert upper.check()==(ROOT/'results/upper.txt').read_text()
    print('Sharp local bound reproduced.')
    for name,status in [('old/weave-32.nae','SAT'),('results/earlier-miss.nae','SAT'),('results/no-support.nae','OPEN')]:
        n,F=solve.read(ROOT/name);x,a=solve.solve(n,F)
        assert a['status']==status
        if x:assert verify.valid(F,x)
        print(name,status,a['route'])
    n,F=solve.read(ROOT/'old/weave-32.nae')
    c=unpack(ROOT/'results/cube-32.json.gz')
    assert cube.check(n,F,c) and cube.template(c)==(ROOT/'results/free-960.txt').read_text().strip()
    print('The saved product and its 960-star template are valid.')
def main():
    if not __debug__:raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    args=parser.parse_args()
    for row in (ROOT/'FROZEN.txt').read_text().splitlines():
        h,p=row.split()
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    if args.quick:return quick()
    with tempfile.TemporaryDirectory() as folder:
        q=Path(folder)
        def job(script,*params):
            subprocess.run([sys.executable,'-B','-u',str(ROOT/script),str(q),*params],cwd=ROOT,check=True)
        job('panels.py','prior','small','new','density','large')
        for s in ['ablate','walk','obstruction','verify','upper','liftcheck','audit']:job(s+'.py')
        compare(q)
if __name__=='__main__':main()
