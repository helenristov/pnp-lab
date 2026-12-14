"""Check evidence, rederive all tables, and optionally repeat every experiment."""
from pathlib import Path
import argparse,sys
from tempfile import TemporaryDirectory
from locks import ROOT
import verify, summarize

def same(base,dest,paths):
    for p in sorted(paths):
        assert (dest/p).read_text()==(base/p).read_text(),p

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    base=ROOT/'data'
    with TemporaryDirectory() as name:
        dest=Path(name)
        folder=base
        if args.full:
            import audit,certify,search
            for group in ['original','holdout','larger']:
                for module in (search,audit,certify):
                    module.run(group,dest,args.workers)
            folder=dest
        print(verify.verify(folder),flush=True)
        summarize.run(folder,dest)
        paths={p.name for p in dest.iterdir()}
        if args.full:assert paths=={p.name for p in base.iterdir()}
        same(base,dest,paths)
        print(len(paths),'regenerated data files match.')
        print('All checks passed.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep Python assertions enabled.')
    main()
