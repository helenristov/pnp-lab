"""Quick certificate tests or full independent reconstruction of Note 10."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import sys
from itertools import chain
from census import ROOT, cases, dimacs
from probes_run import additional,summary
from repair import verify
from study import inspect,summarize
from crosscheck import small

DATA=ROOT/'data'


def records(name):
    return [json.loads(line) for line in (DATA/name).read_text().splitlines()]


def quick():
    base=records('audit.jsonl')
    runs=records('proofs.jsonl')
    assert len(base)==200 and len(runs)==300
    old=json.loads((DATA/'summary.json').read_text())
    probe=json.loads((DATA/'proofs.json').read_text())
    for j,(name,n,F) in enumerate(chain(cases(),additional())):
        r=runs[j]
        assert r['name']==name
        if j>=200:continue
        a=base[j]
        assert a['name']==name and a['keys']==r['models'] and a['hindsight_min']==r['hindsight']
        if a['certificate']:assert verify(n,F,a['certificate'])
    for j,g in enumerate(['prior','fresh','additional']):
        assert summary(runs[j*100:j*100+100])==probe[g]
        if j<2:assert summarize(base[j*100:j*100+100])==old[g]
    for x in old['examples']:
        assert json.loads(json.dumps(inspect(x['name'],*dimacs(x['name']))))==x
    assert sum(r['models']>0 for r in runs)==269
    assert sum(bool(r['live']) for r in runs)==136
    assert sum(r['first_kind']=='two_sided' and r['solutions_seen']==0 for r in runs)==17
    assert sum(r['first_kind']=='two_sided' and r['solutions_seen']==0
               and r['first_target'] not in r['pure'] for r in runs)==8
    assert small()==json.loads((DATA/'crosscheck.json').read_text())['small']
    print('Passed the three examples, stored tree certificates, summary checks and small truth tables.')


def full():
    with TemporaryDirectory() as tmp:
        out=Path(tmp)
        for fn in ('study','probes_run','check_gate','fixed','crosscheck'):
            print('Replaying',fn,flush=True)
            argv=[sys.executable,'-B',str(ROOT/(fn+'.py')),'--out',tmp]
            if fn=='crosscheck':argv+=['--records',str(out/'proofs.jsonl')]
            subprocess.run(argv,check=True,cwd=ROOT)
        assert {p.name for p in out.iterdir()}=={p.name for p in DATA.iterdir()}
        for p in sorted(out.iterdir()):
            assert p.read_text()==(DATA/p.name).read_text(),p.name
        print('All',len(list(out.iterdir())),'generated files agree with the delivered records.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep Python assertions enabled.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--full',action='store_true')
    opts=cli.parse_args()
    quick()
    if opts.full:full()
