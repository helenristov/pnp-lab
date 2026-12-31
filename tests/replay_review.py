"""Read-only review of all historical Frontier rows. Run with Python 3.12."""
import argparse
import csv
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'solvers/frontier'))
import measure
import run_flagships as flags


def replay(task):
    group, family, name, n, clauses = task
    result = measure.solve(n, clauses, order=measure.LEGACY_ORDER)
    if result['status'] != 'UNKNOWN':
        measure.check(n, clauses, result)
    return (group, family, name), result['status'], len(result.get('xor', {}).get('equations', []))


def ledger(path):
    with path.open() as stream:
        out = {}
        for row in csv.DictReader(stream):
            assert row['case'] not in out
            out[row['case']] = row
        return out


def proof_counts(current):
    directory = ROOT / 'research-notes/repair-proofs'
    saved = ledger(directory / 'crosscheck.csv')
    new = ledger(current)
    cases = ledger(directory / 'proofs.csv')
    assert len(saved) == 3583 and saved.keys() == new.keys()
    deltas = {}
    for key, row in saved.items():
        assert row['ours'] == row['dpr_trim'] == new[key]['ours'] == new[key]['dpr_trim'] == 'VERIFIED'
        deltas[key] = int(new[key]['lines']) - int(row['lines'])
    common = {k for k in cases if cases[k]['verified'] == 'True'}
    assert len(common) == 1045
    assert all(deltas[k] == int(cases[k]['repairs']) for k in common)
    assert {k: d for k, d in deltas.items() if k not in common and d} == {'php-3': 1}
    print('Total lines, archived and replayed:', sum(int(r['lines']) for r in saved.values()),
          sum(int(r['lines']) for r in new.values()), 'changed rows:', sum(bool(v) for v in deltas.values()))


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--crosscheck', type=Path, help='fresh default crosscheck.csv from another checkout')
    parser.add_argument('--flagships', type=Path, help='fresh flagships.csv from another checkout')
    args = parser.parse_args()
    if args.crosscheck:
        proof_counts(args.crosscheck)
    tasks = measure.tasks(False)
    saved = flags.frontier_verdicts('runs')
    historic = flags.frontier_verdicts('flagships')
    assert len(saved) == len(historic) == len(tasks) == 2855
    assert saved.keys() == historic.keys() == {t[:3] for t in tasks}
    if args.flagships:
        with args.flagships.open() as stream:
            fresh = flags.indexed(csv.DictReader(stream))
        assert fresh.keys() == historic.keys()
    totals = Counter()
    with Pool(args.workers) as pool:
        for task, (key, verdict, equations) in zip(tasks, pool.imap(replay, tasks, chunksize=4), strict=True):
            row = flags.matched(saved, task)
            assert row['frontier'] == historic[key]['frontier'] == verdict, key
            assert all(row[f] == historic[key][f] for f in ('n', 'm'))
            totals[verdict] += 1
            totals['xor proofs'] += bool(equations)
            totals['equations'] += equations
            for solver in flags.SOLVERS:
                answer = historic[key][solver]
                if args.flagships:
                    assert flags.matched(fresh, task)[solver] == answer, (key, solver)
                if answer in ('SAT', 'UNSAT'):
                    totals[solver] += 1
                    assert verdict in (answer, 'UNKNOWN'), (key, solver)
    print(totals)
    assert totals == {'SAT': 323, 'UNSAT': 220, 'UNKNOWN': 2312, 'xor proofs': 72,
                      'equations': 2640, 'Native-SCC': 2842, 'Unified-SCC': 2561}


if __name__ == '__main__':
    main()
