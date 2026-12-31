"""Compare the repository's opt-in bounded route with the pinned Mixed study."""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
from io import StringIO
import json
import multiprocessing as mp
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from bounded_mixed import graph_order, run

ARCHIVE = HERE / 'LockLab-Mixed-60-Checks.zip'
PREFIX = 'LockLab-Mixed-60-Checks/'


def cases():
    with ZipFile(ARCHIVE) as z:
        def read(path):
            return z.read(PREFIX + path)

        for line in read('SHA256SUMS').decode().splitlines():
            digest, path = line.split('  ')
            assert sha256(read(path)).hexdigest() == digest, path
        for f in ('LockLab-Mixed-60.csv', 'structure-only.csv'):
            assert (HERE / f).read_bytes() == read('results/' + f)
        assert (HERE / 'LockLab-Mixed-60.pdf').read_bytes() == read('LockLab-Mixed-60.pdf')
        assert read('original/prior.csv') == (HERE.parent / 'multi-clause' /
                                              'LockLab-Frontier-Multi-Mixed.csv').read_bytes()
        prior = list(csv.DictReader(StringIO(read('original/prior.csv').decode())))
        raw = list(map(json.loads, gzip.decompress(read('original/mixed.jsonl.gz')).splitlines()))
        with (HERE / 'LockLab-Mixed-60.csv').open(newline='') as f:
            added = {r['name']: r for r in csv.DictReader(f)}
        with (HERE / 'LockLab-Mixed-180.csv').open(newline='') as f:
            combined = list(csv.DictReader(f))
        assert len(raw) == len(prior) == len({r['input_sha256'] for r in prior}) == 180
        assert len(added) == 60
        totals = Counter()
        pending = []
        for c, old, joined in zip(raw, prior, combined, strict=True):
            n, rows, name = c['n'], c['rows'], c['name']
            digest = sha256(json.dumps([n, rows], separators=(',', ':')).encode()).hexdigest()
            assert name == old['name'] and digest == c['input_sha256'] == old['input_sha256']
            assert joined == dict(name=name, n=str(n), clauses=str(len(rows)), extras=old['extras'],
                                  in_main_benchmark=old['in_main_benchmark'], projected_rank=old['rank'],
                                  direct_cap=old['cap'], direct=old['frontier'],
                                  bounded_backdoor=added.get(name, {}).get('bounded_frontier', 'NOT_RUN'),
                                  verdict=old['reference'], reference=old['reference'], input_sha256=digest)
            if old['frontier'] != 'UNKNOWN':
                assert old['frontier'] == old['reference'] and name not in added
                totals[old['frontier']] += 1
                continue
            record = added.pop(name)
            assert record['input_sha256'] == digest and old['in_main_benchmark'] == '0'
            expected = json.loads(gzip.decompress(read(f'results/evidence/{name}.json.gz')))
            assert expected.pop('name') == name and expected.pop('input_sha256') == digest
            assert graph_order(n, rows) == (expected['basis'], expected['N_bits'])
            assert record['bounded_frontier'] == expected['answer']['status'] == old['reference']
            totals[record['bounded_frontier']] += 1
            pending.append((name, n, rows, expected))
        assert not added and len(pending) == 60 and totals == {'SAT': 98, 'UNSAT': 82}
    print('PASS 180 distinct inputs, 60 matching graph orders and budgets, 98 SAT and 82 UNSAT.')
    return sorted(pending, key=lambda item: -item[1])


def reproduce(item):
    name, n, rows, expected = item
    assert run(n, rows) == expected, name
    return name


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--regenerate', action='store_true', help='also regenerate all 60 witnesses')
    p.add_argument('--workers', type=int, default=4)
    args = p.parse_args()
    pending = cases()
    if args.regenerate:
        with mp.Pool(args.workers) as pool:
            for name in pool.imap_unordered(reproduce, pending):
                print('PASS', name, flush=True)
        print('PASS 60 regenerated answers, certificates and traversal statistics.')
