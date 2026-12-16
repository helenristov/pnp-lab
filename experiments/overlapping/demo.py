"""One fast example from each of the three stress variants. No compiler needed.
Pass an optional new directory to export the three formulas as DIMACS."""
from paired import generate,decode,rank,rows,pattern,digest,reading,DATA,Path,dimacs
import sys
def demo(folder=None):
    if not __debug__:raise SystemExit('Leave Python assertions enabled.')
    s=128;n=2*s;seed=19212803;v=0
    ref={r['state']:r for r in reading(DATA/'stress.csv') if int(r['seed'])==seed and int(r['variant'])==v}
    orig=next(r for r in reading(DATA/'paired.csv') if int(r['seed'])==seed and int(r['variant'])==v)
    eq=None
    if folder is not None:folder.mkdir(exist_ok=False,parents=True)
    print('256 dials  |  support seed',seed,' |  signing',v)
    print('Variant        Same (A,b)?   Verified keys returned   Count in checked tree')
    for state in ('plain','active','impossible'):
        f=generate(s,seed,state)[v]
        table=list(rows(f))
        if eq is None:eq=table
        assert table==eq and rank(a for a,b in table)==n
        keys,layers=decode(n,f)
        r=orig if state=='plain' else ref[state]
        assert digest(n,f)==r['sha256']
        expected=orig['keys'] if state=='plain' else r['models']
        assert ' '.join(pattern(x,n) for x in keys)==expected
        if folder is not None:(folder/(state+'.cnf')).write_bytes(dimacs(n,f))
        print(f"{state:14} {'yes':14} {str(len(keys)) if keys else 'OPEN':24} {len(expected.split())}")
    print('Equality above is for the parity equations (A,b).')
    print('OPEN alone never proves impossibility. Run replay.py to recheck the trees.')
if __name__=='__main__':demo(Path(sys.argv[1]) if len(sys.argv)>1 else None)
