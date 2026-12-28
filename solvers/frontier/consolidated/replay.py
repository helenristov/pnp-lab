"""Replay the December 2026 Frontier reconciliation against repository inputs."""
import argparse
import csv
import gzip
import json
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
P11 = ROOT / 'research-notes/repair-proofs'
sys.path[:0] = [str(HERE.parent), str(P11)]
import families
import check
import check_dpr

if not __debug__:
    raise RuntimeError('The Frontier checker requires Python assertions. Disable -O.')


def table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def key(r):
    return r['family'], r.get('case', r.get('name')), int(r['n'])


def norm(n, rows):
    return n, tuple(sorted(tuple(sorted(row)) for row in rows))


def original_cases():
    # Prior coverage comes from recorded verification, not a fresh Paper 11 replay.
    checked = {key(r) for r in table(P11 / 'crosscheck.csv')
               if r['ours'] == r['dpr_trim'] == 'VERIFIED'}
    proved = {key(r): int(r['m']) for r in table(P11 / 'proofs.csv')
              if r['status'] == 'UNSAT' and r['verified'] == 'True'}
    assert set(proved) <= checked
    known = {}
    with gzip.open(ROOT / 'benchmarks/data/inputs.jsonl.gz', 'rt') as f:
        for name, family, n, rows in map(json.loads, f):
            k = family, name, n
            if k in proved:
                assert len(rows) == proved[k]
                known[norm(n, rows)] = name
    assert len(known) == len(proved)
    todo, counts = {}, Counter()
    for r in table(HERE.parent / 'results/flagships.csv'):
        if 'unverified' not in (r['Native-SCC note'], r['Unified-SCC note']):
            continue
        assert r['Native-SCC note'] == r['Unified-SCC note'] == 'unverified'
        assert r['Native-SCC'] == r['Unified-SCC'] == 'UNSAT'
        name, n, m = r['name'], int(r['n']), int(r['m'])
        if r['group'] == 'LockLab benchmark':
            assert proved[key(r)] == m
            counts['direct'] += 1
            continue
        if r['group'] == 'Repository CNF files':
            # The six files use one clause per line and no comments.
            header, *lines = (ROOT / name).read_text().splitlines()
            assert header.split() == ['p', 'cnf', str(n), str(m)]
            rows = [tuple(map(int, line.split())) for line in lines]
            assert all(row[-1] == 0 for row in rows)
            rows = [row[:-1] for row in rows]
            stem = Path(name).stem
        else:
            assert r['group'] == 'Random 3-SAT, n=100' and n == 100
            ratio = float(r['family'].split()[1])
            seed = int(name.split('-')[1])
            assert name == f'r{ratio}-{seed}' and 0 <= seed < 40
            _, rows = families.random_3sat(n, ratio, 1000 * seed + int(ratio * 100))
            stem = name
        assert len(rows) == m
        identity = norm(n, rows)
        if identity in known:
            assert known[identity] == 'uuf50-01'
            counts['alias'] += 1
            continue
        counts['new'] += 1
        if identity not in todo:
            todo[identity] = (stem, n, rows, [])
        todo[identity][3].append(name)
    assert counts == {'direct': 1025, 'alias': 1, 'new': 66}
    cases = sorted(todo.values())
    assert len(cases) == len({c[0] for c in cases}) == 63
    return cases


def verify(n, rows, proof):
    lemmas = [list(map(int, line.split())) for line in proof.splitlines()]
    assert all(line[-1] == 0 and 0 not in line[:-1] for line in lemmas)
    assert lemmas[-1] == [0] and [0] not in lemmas[:-1]
    check.check(n, rows, {'status': 'UNSAT', 'proof': [l[:-1] for l in lemmas]})
    ok, msg, counts = check_dpr.check(rows, proof)
    assert ok and counts['rup'] == len(lemmas), (msg, counts)
    try:
        check.check(n, rows, {'status': 'UNSAT', 'proof': [[]]})
    except AssertionError:
        pass
    else:
        raise ValueError('Frontier accepted the unsupported empty clause')
    assert not check_dpr.check(rows, '0\n')[0]
    return len(lemmas)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--drat-trim', type=Path, help='Optional external verifier executable')
    args = parser.parse_args()
    results = []
    with zipfile.ZipFile(HERE / 'certificates.zip') as z, tempfile.TemporaryDirectory() as tmp:
        assert len(z.namelist()) == len(set(z.namelist())) == 126
        for stem, n, rows, names in original_cases():
            cnf = z.read(stem + '.cnf')
            expected = f'p cnf {n} {len(rows)}\n' + ''.join(
                ' '.join(map(str, r)) + ' 0\n' for r in rows)
            assert cnf == expected.encode(), stem
            proof = z.read(stem + '.rup')
            length = verify(n, rows, proof.decode('ascii'))
            if args.drat_trim:
                for ext, data in [('cnf', cnf), ('rup', proof)]:
                    (Path(tmp) / ('case.' + ext)).write_bytes(data)
                run = subprocess.run([str(args.drat_trim.resolve()), 'case.cnf', 'case.rup', '-f'],
                                     cwd=tmp, capture_output=True, text=True, check=True)
                assert 's VERIFIED' in run.stdout.splitlines(), (stem, run.stdout)
            results.append([stem, str(n), str(len(rows)), str(length), sha256(cnf).hexdigest(),
                            sha256(proof).hexdigest(), ' | '.join(names)])
            print(stem, length, 'PASS', flush=True)
    with (HERE / 'manifest.csv').open(newline='') as f:
        assert results == list(csv.reader(f))[1:]
    print('63 proofs verified,', sum(int(r[3]) for r in results), 'RUP lines')
    print('1092 original records = 1025 direct + 1 alias + 66 covered by 63 proofs')
    print('External drat-trim:', 'PASS' if args.drat_trim else 'skipped')


if __name__ == '__main__':
    main()
