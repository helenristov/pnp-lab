"""Check saved Frontier and backdoor answers without running the solver."""
import sys, json, hashlib, csv
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError("Enable assertions")
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'solvers/frontier'))
from check import check
source=Path(sys.argv[2] if len(sys.argv)>2 else 'holdout.jsonl')
counts=Counter()
with source.open() as raw, source.with_suffix('.csv').open(newline='') as info:
    for line,r in zip(raw,csv.DictReader(info),strict=True):
        rec=json.loads(line)
        n,rows=rec['n'],rec['rows']
        assert rec['case']==r['case'] and n==int(r['n']) and len(rows)==int(r['m'])
        assert hashlib.sha256(json.dumps([n,rows],separators=(',',':')).encode()).hexdigest()==rec['input_sha256']==r['input_sha256']
        for name in ['frontier','tree']:
            a=rec[name]
            assert r[name]==a['status']
            if r[name]!='UNKNOWN':check(n,rows,a)
            counts[name,r[name]]+=1
        for field in ['depth','leaves','nodes']:
            assert rec['tree']['stats'][field]==int(r[field])
        assert int(r['tree_checked'])==int(r['tree']!='UNKNOWN')
assert counts
print('Checked all definitive answers',dict(counts))
