"""Rebuild deterministic experiment outputs and compare the archived records."""
from pathlib import Path
import tempfile,sys,gzip
from run import HOME,build,do
from residual import go
from controls import controls,tamper
def compare(ref,now):
    items=sorted(x.relative_to(ref) for x in ref.rglob('*') if x.is_file())
    other=sorted(x.relative_to(now) for x in now.rglob('*') if x.is_file())
    assert items==other,(set(items)-set(other),set(other)-set(items))
    for p in items:
        read=lambda x:gzip.decompress(x.read_bytes()) if x.suffix=='.gz' else x.read_bytes()
        assert read(now/p)==read(ref/p),str(p)
    print('Identical results (gzip after decompression)',len(items))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        loc=Path(tmp);exe=build(loc/'build')
        do(exe,loc/'results',int(sys.argv[1]) if len(sys.argv)>1 else 2)
        go(loc/'results',exe)
        controls(loc/'results',exe)
        tamper(loc/'results',exe)
        compare(HOME/'results',loc/'results')
