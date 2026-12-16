"""Regenerate the study in temporary storage, then compare every research output."""
from storage import ROOT,unpack
from pathlib import Path
import argparse,tempfile,sys,gzip
from concurrent.futures import ThreadPoolExecutor
from subprocess import run
def compare(p,exclude=()):
    ref=ROOT/'results'
    pick=lambda folder:{z.relative_to(folder) for z in folder.rglob('*') if z.is_file() and z.relative_to(folder).parts[0] not in exclude}
    first,second=pick(ref),pick(p)
    assert first==second,first.symmetric_difference(second)
    for f in sorted(first):
        plain=lambda q:gzip.decompress(q.read_bytes()) if q.suffix=='.gz' else q.read_bytes()
        assert plain(p/f)==plain(ref/f),f
    print('Identical scientific outputs after decompression:',len(first))
def quick():
    from trials import unit
    from method import read,decide
    from check import check_wide
    with tempfile.TemporaryDirectory() as temp:unit(Path(temp))
    for name in ('old-plane-9','old-three-12','old-three-27','old-cycle-27','turn-7','straight-7','swap-7','weave-32'):
        n,f=read(ROOT/'results/bridge'/(name+'.nae'))
        verdict,x,p=decide(n,f)
        z=unpack(ROOT/'results/bridge'/(name+'.result.json.gz'))
        assert verdict==z['status'] and p['count']==z['count']
        if name=='weave-32':assert check_wide(n,f,p['trace'])==6**32
        print(name,verdict,p['route'],p['count'] if p['count'] is not None else 'one key')
def main():
    if not __debug__:raise RuntimeError('Leave assertions enabled.')
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--groups',action='store_true')
    args=parser.parse_args()
    if args.quick:return quick()
    with tempfile.TemporaryDirectory() as temp:
        dest=Path(temp)
        def job(script):
            run([sys.executable,'-B','-u',str(ROOT/script),str(dest)],check=True,cwd=ROOT)
        with ThreadPoolExecutor(2) as pool:
            if not args.groups:f=pool.submit(job,'lifts.py')
            for s in ('trials.py','stress.py','finaltest.py'):job(s)
            if args.groups:
                compare(dest,('bridge','lifts.csv','misses.csv','guarantees.csv'))
                return
            f.result()
        job('review.py');compare(dest)
if __name__=='__main__':main()

