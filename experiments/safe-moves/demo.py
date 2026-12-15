"""Build the offline working example from its unlabelled formula and checked backbone."""
from pathlib import Path
from cnf import read
import json
from diagnose import verify


def build(ex,dest):
    n,f=read(ex/'lock128.cnf')
    cert=json.loads((ex/'lock128.json').read_text())
    fixed=verify(n,f,cert)
    assert n==128 and len(fixed)==121
    payload=json.dumps(dict(cnf=f,keys=cert['keys'],tree=cert['tree']),separators=(',',':'))
    src=Path(__file__).with_name('demo-template.html').read_text()
    dest.write_text(src.replace('__CASE__',payload))


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    root=Path(__file__).resolve().parent
    build(root/'examples',root/'LockLab-121.html')
