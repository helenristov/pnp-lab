"""Replay the pilot's original SATLIB cases, independent of the timing experiment."""
from pathlib import Path
from urllib.request import urlopen
import argparse, tarfile, csv
from locklab import Solver, parse, HOME
from satlib import digest, ROOT

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archives',type=Path,default=HOME/'archives')
    folder=p.parse_args().archives
    folder.mkdir(exist_ok=True,parents=True)
    with (HOME/'pilot_reference.csv').open() as f:
        reference={(r['id'],r['solver']):r for r in csv.DictReader(f)}
    engines={'unified':Solver('baseline'),'combined':Solver('improved')}
    counts={}
    for line in (HOME/'pilot.sha256').read_text().splitlines():
        sha,name=line.split()
        path=folder/name
        if not path.exists():
            with urlopen(ROOT+name,timeout=90) as fp: buf=fp.read()
            if digest(buf)!=sha: raise ValueError(name)
            path.write_bytes(buf)
        if digest(path.read_bytes())!=sha: raise ValueError(name)
        with tarfile.open(path) as archive:
            for m in archive.getmembers():
                if not m.isfile() or not m.name.endswith('.cnf'): continue
                n,f=parse(archive.extractfile(m).read().decode())
                ident=Path(m.name).stem
                for policy,s in engines.items():
                    old=reference.pop((ident,policy))
                    a=s.solve(n,f)
                    now=dict(a['work'],status=a['status'],key=a['key'] or '')
                    for k in old.keys()-{'id','solver'}:
                        if old[k]!=str(now[k]): raise ValueError((ident,policy,k,old[k],now[k]))
                counts[n]=counts.get(n,0)+1
        print('Matched',name,flush=True)
    if reference or counts!={75:200,100:2000,125:200}: raise ValueError('Incomplete replay')
    print('All 4,800 outcomes, keys and archived work counters match.',counts)

if __name__=='__main__': main()
