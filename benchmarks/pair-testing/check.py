"""Check the arithmetic of the published tables with Python's standard library."""
import csv
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / name).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))

def check(tag, size, methods):
    rows = read(tag + '-times.csv')
    scores = read(tag + '-scores.csv')
    assert len(rows) == len({r['id'] for r in rows}) == size
    assert len(rows[0]) == methods + 3
    assert {s['solver'] for s in scores if s['group']=='all'} == set(rows[0]) - {'id','group','label'}
    for score in scores:
        group = score['group']
        sample = [r for r in rows if group=='all' or r['group']==group or
                  (group=='aim' and r['group'].startswith('aim'))]
        calls, completed = [], []
        sat = timeouts = 0
        for r in sample:
            values = r[score['solver']].split('/')
            assert len(values)==3 and r['label'] in ('SAT','UNSAT')
            times = [2000 if v=='T' else int(v)/1000 for v in values]
            calls.extend(times)
            timeouts += values.count('T')
            if 'T' not in values:
                completed.append(median(times))
                sat += r['label']=='SAT'
        actual = len(sample), len(completed), sat, len(completed)-sat, timeouts
        assert actual == tuple(int(score[k]) for k in ('total','completed','sat','unsat','timeouts')), score
        assert abs(mean(calls)-float(score['par2_ms'])) <= 0.000051, score
        assert abs(mean(completed)-float(score['mean_ms'])) <= 0.000051, score
    print(tag, size * methods * 3, 'calls checked')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable assertions.')
    check('23',192,8)
    check('24-satlib',1224,5)
    check('24-graphs',200,5)
