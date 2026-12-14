"""Check Note 08 records, replay the flip proofs and validate original keys."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from audit_masks import large_keys
from grids import all_keys, make, bit, true
from verify27 import TABLE, GUARDS
from illustration import draw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = HERE / 'final'


def load(name):
    return json.loads((DATA/name).read_text(encoding='utf-8'))


def lines(name):
    return list(map(json.loads, (DATA/name).read_text(encoding='utf-8').splitlines()))


def check_sample(label, n, sat, unsat, miss, totals):
    rows = lines(label + '.jsonl')
    assert len(rows) == len({r['case'] for r in rows}) == n
    results = Counter(r['status'] for r in rows)
    assert results == dict(SAT=sat, UNSAT=unsat)
    assert all(r['truth'] == r['status'] for r in rows)
    assert sum(r['paired'] == 'UNKNOWN' for r in rows) == miss
    summary = load(label + '-summary.json')['all']
    assert summary['status'] == results
    for field, value in zip(('with_pair_calls', 'calls', 'direct_calls'), totals, strict=True):
        assert sum(r[field] for r in rows) == value == summary[field]
    stalls = [r for r in rows if r['original'] == 'UNKNOWN']
    assert all(r['source'] == 'refutation' and r['status'] == 'SAT' for r in stalls)
    return {r['case'] for r in stalls}


def main():
    if not __debug__:
        raise SystemExit('Enable assertions.')
    assert draw() == (HERE/'turn.svg').read_text(encoding='utf-8')
    for name, digest in load('inputs.json').items():
        assert sha256((HERE.parent/'proof-gaps'/name).read_bytes()).hexdigest() == digest, name
    for script, log, args in [('verify27', 'verifier.txt', []), ('demo', 'demo.txt', []),
                             ('validate', 'verified.txt', ['--repo', str(REPO)])]:
        text = subprocess.check_output([sys.executable, '-B', '-X', 'utf8', script+'.py', *args],
                                       cwd=HERE, encoding='utf-8')
        assert text == (DATA/log).read_text(encoding='utf-8'), script
    old = check_sample('captured', 120, 116, 4, 0, (164354, 33759, 1117))
    new = check_sample('new', 100, 92, 8, 1, (173632, 66665, 1209))
    assert (len(old), len(new)) == (87, 37)
    for name, first, total, solved in [('certificates', 79, 202, 55), ('triggered', 73, 154, 18)]:
        rows = [r for r in lines(name+'.jsonl') if 'rounds' in r]
        assert len(rows) == 87 and {r['case'] for r in rows} == old
        assert sum('audit' in r['rounds'][0] for r in rows) == first
        assert sum('audit' in s for r in rows for s in r['rounds']) == total
        assert sum(r['status'] == 'SAT' for r in rows) == solved
    cohort = {r['case'] for r in lines('certificates.jsonl') if r['base']=='UNKNOWN' and r['base_trace']}
    partial = lines('partial.jsonl')
    assert len(cohort) == len(partial) == 39 and {r['name'] for r in partial} == cohort
    with (HERE.parent/'proof-gaps/results/pairs.jsonl').open(encoding='utf-8') as fp:
        previous = {r['case']: r for r in map(json.loads, fp)}
    assert set(previous) == cohort
    for row in partial:
        assert row['hits'] <= previous[row['name']]['exact_pairs_uncovered']
        assert row['early_status'] == 'SAT'
    assert sum(r['exact_pairs_uncovered'] for r in previous.values()) == 237
    assert sum(r['hits'] for r in partial) == 234
    assert sum(r['distinct'] for r in partial) == 78
    assert sum(r['after']=='SAT' for r in partial) == 27
    assert sum(r['before'] for r in partial) == 3
    assert sum(r['first_full'][0] for r in partial) == 24426
    assert sum(r['early_cost'] for r in partial) == 30750
    small = all_keys(make(True), 18)
    assert (len(small), sum(true(x, 1) for x in small)) == (92, 60)
    large = large_keys()
    for x in large:
        if not true(x, 18):
            row = ''.join(str(int(true(x, i))) for i in GUARDS)
            y = x ^ sum(bit(t) for t in TABLE[row])
            assert y in large and true(y, 18)
    assert (len(large), sum(true(x, 18) for x in large)) == (1221, 864)
    assert [(r['tested'], r['successful']) for r in load('masks.json')['1221']] == [
        (54, 0), (1404, 0), (17550, 0)]
    assert [(r['tested'], r['successful']) for r in load('masks.json')['92']] == [(36, 0), (612, 54)]
    direct = (DATA/'all-guards.txt').read_text().splitlines()
    grouped = (DATA/'quotient.txt').read_text().splitlines()
    assert f'Covered {54 * 2**26}' in direct and f'covered {54 * 2**26}' in grouped
    assert 'Success 1201192' in direct and 'successful 1201192' in grouped
    assert 'Size 3 wins 3' in direct and sum(int(x.split()[-1]) for x in direct if x.startswith('Size ')) == 1201192
    print('Note 08 checked 208 keys, 12 impossibilities, both samples and the 27-dial certificate.')


if __name__ == '__main__':
    main()
