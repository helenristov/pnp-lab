"""Verify deterministic content with python replay.py [number of worker processes].
Use --compare DIRECTORY to inspect an already regenerated set."""
from pathlib import Path
from tempfile import TemporaryDirectory
from instances import DATA,HOME
import subprocess as sp
import sys,gzip,hashlib,os
def compare(p):
    files={x.name for x in DATA.iterdir()}-{'timings.csv','machine.json'}
    assert files=={x.name for x in p.iterdir()},'Unexpected file set'
    for f in sorted(files):
        read=lambda x:gzip.decompress(x.read_bytes()) if x.suffix=='.gz' else x.read_bytes()
        if read(DATA/f)!=read(p/f):raise ValueError(f+' mismatch')
    print('All',len(files),'recomputed files match, comparing decompressed text for gzip.')
    print('The paired-times summary uses the two stored timing inputs. Runtime measurements are not regenerated.')
def main():
    if not __debug__:raise SystemExit('Enable Python assertions.')
    if len(sys.argv)>1 and sys.argv[1]=='--compare':return compare(Path(sys.argv[2]))
    jobs=str(int(sys.argv[1]) if len(sys.argv)>1 else 4)
    assert int(jobs)>0
    with TemporaryDirectory() as td:
        for call in [('study.py','existing',td,jobs),('study.py','fresh',td,jobs),('verify.py',td,jobs),('diagnostic.py',td,jobs),('control.py',td,jobs),('examples.py',td),('paired.py',td,jobs),('stress.py',td,jobs),('metrics.py',td)]:
            print('Running',call[0],flush=True)
            sp.run([sys.executable,'-B',*call],check=True,cwd=HOME)
        compare(Path(td))
if __name__=='__main__':main()
