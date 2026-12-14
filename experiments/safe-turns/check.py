"""Reproduce the results and compare them with the bundled records."""
from pathlib import Path
from tempfile import TemporaryDirectory
from json import loads, dumps
from audit import run
from replay import run as replay
from previous import run as prior
from safe_turn import load_dimacs
from discover import discover, verify

ROOT = Path(__file__).resolve().parent

def check():
    if not __debug__:
        raise SystemExit("Please run with assertions enabled.")
    data = ROOT / 'data'
    for label,n,depth in [('barrier',27,2), ('challenge',18,1)]:
        F = load_dimacs(ROOT/'inputs'/(label+'.cnf'))
        cert = discover(F,depth)
        assert cert is not None
        cert['clause_checks'] = verify(F,cert)
        assert cert['clause_checks'] is not None
        assert cert == loads((data/f'discovered{n}.json').read_text())
        print(f'{n} dials. Verified all {cert["clause_checks"]} affected clause cases.')
    assert replay() == loads((data/'replay.json').read_text())
    print('Both grids, 40 signed permutations, damaged trees and 100 controls passed.')
    assert prior() == loads((data/'previous.json').read_text())
    print('Exact fixed and adaptive minima reproduced on the two prior examples.')
    with TemporaryDirectory() as td:
        record = run(save=Path(td))
        assert loads(dumps(record)) == loads((data/'results.json').read_text())
        for f in data.glob('*.cnf'):
            assert (Path(td)/f.name).read_text() == f.read_text()
        assert sum(r['choices'] for r in record['exact'].values()) == 24032
        assert sum(r['source_keys_checked'] for r in record['discovery']) == 6600
        assert sum(r['pairs_checked'] for r in record['probes']) == 355
    print('Small exhaustive checks, switch families, probes and reductions passed.')

if __name__ == '__main__':
    check()
