"""Domain checks, proof tampering and a one-row deletion. No solver timing."""
from random import Random
from pathlib import Path
from hashlib import sha256
from collections import Counter
import subprocess as sp
import numpy as np,sys,copy
from construct import sample,base
from discover import solve
from audit import verify,proofs
from run import save,HOME
from template import versions,dim
from mini import enumerate_keys
def controls(path,exe):
    run=[]
    for n in (96,128,160,192,224,256):
        for j in range(24):
            seed=19000000+n*100+j
            rng=Random(seed)
            rows=[tuple(v*rng.choice((1,-1)) for v in rng.sample(range(1,n+1),3)) for _ in range((426*n+50)//100)]
            data=(f'p cnf {n} {len(rows)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in rows)).encode()
            info,ev,_=solve(n,np.array(rows,np.int32),exe/'local')
            assert info['result']=='OPEN' and info['patches']==0
            run.append(dict(seed=seed,n=n,m=len(rows),sha256=sha256(data).hexdigest(),patches=info['patches'],answer=info['result']))
    save(path/'scope.csv',run)
    f=versions()['free']
    del f[0,39,78]
    keys,nodes=enumerate_keys(dim(f))
    info,ev,_=solve(81,np.array(dim(f),np.int32),exe/'local')
    assert len(keys)==4 and info['result']=='OPEN'
    (path/'deletion.txt').write_text(f"Deleted support (1,40,79) from free.cnf. Detector {info['result']}. Independent count {len(keys)} using {nodes} nodes.\n")
    print('Random domain checks',len(run),'OPEN. One-row deletion OPEN, exact count',len(keys))

def tamper(path,exe):
    n,f,_=sample('dense',1,20261215,'free')
    original=proofs(path/'proofs/dense-1-20261215-free.json.gz')
    assert verify(n,f,original,exe/'check')[1]==4
    for j in range(3):
        log=copy.deepcopy(original)
        if j==0:log['events'][0][2]=[0]
        if j==1:log['events'][0][1][0]=log['events'][0][1][1]
        if j==2:log['mapping'][5]*=-1
        try:verify(n,f,log,exe/'check')
        except (AssertionError,sp.CalledProcessError):continue
        raise AssertionError('corrupt proof accepted')
    print('Three altered certificates rejected. A checker rejection line on stderr is expected.')
if __name__=='__main__':controls(Path(sys.argv[1]),Path(sys.argv[2]));tamper(HOME/'results',Path(sys.argv[2]))
