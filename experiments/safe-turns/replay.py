"""Run the two structural detectors on prior inputs. No solution labels needed."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from random import Random
import json
from safe_turn import find_rule, load_dimacs
from discover import discover, verify
from previous import keys_for_grids, verify as check_keys
from audit import scramble

ROOT = Path(__file__).parent
def run():
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    report = {}
    rng = Random(9042026)
    for name,n,depth in [('challenge',18,1), ('barrier',27,2)]:
        F = load_dimacs(ROOT / 'inputs' / (name+'.cnf'))
        rule = discover(F,depth)
        assert rule is not None and verify(F,rule) is not None
        saved = json.loads((ROOT/'data'/f'discovered{n}.json').read_text())
        assert dict(rule,clause_checks=verify(F,rule))==saved
        bad = deepcopy(rule)
        leaf = bad['tree']
        while 'read' in leaf:
            leaf = leaf['zero']
        leaf['flip'] = [abs(rule['target'])]
        assert verify(F,bad) is None
        keys = keys_for_grids(F,n)
        t = rule['target']
        reads = check_keys(keys,t,rule['tree'])
        branches = Counter()
        for x in keys:
            if bool(x & (1<<(abs(t)-1))) == (t>0):
                continue
            node = rule['tree']
            s = ''
            while 'read' in node:
                b = (x >> (node['read']-1)) & 1
                s += str(b)
                node = node['one' if b else 'zero']
            branches[s] += 1
        found = 0
        for _ in range(20):
            shuffled,_ = scramble(F,n,rng)
            alt = discover(shuffled,depth)
            if alt:
                assert verify(shuffled,alt) is not None
                found += 1
        report[name] = dict(target=t, input_keys=len(keys), source_groups=branches,
                            surviving=len(keys)-sum(branches.values()), total_reads=reads,
                            damaged_rejected=True, relabelings=20, certified=found)
    controls = [json.loads(line) for line in
                (ROOT/'inputs'/'new-inputs.jsonl').read_text().splitlines()]
    assert all(c['n']==64 and len(c['rows'])==256 and not c['prefix'] for c in controls)
    report['controls'] = dict(inputs=len(controls),
        selector_hits=sum(find_rule(r['rows']) is not None for r in controls),
        parity_hits=sum(discover(r['rows'], 2) is not None for r in controls))
    return report

if __name__ == '__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
