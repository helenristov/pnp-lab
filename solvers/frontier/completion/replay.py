"""Replay the six supplemental certificates and reconcile benchmark rows."""
import argparse
import csv
import hashlib
import itertools
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRONTIER = HERE.parent
ROOT = FRONTIER.parents[1]
sys.path.insert(0, str(FRONTIER))
import check
import families

if not __debug__:
    raise RuntimeError("Use Python without -O. The checkers rely on assertions.")


def ledger(filename):
    with (FRONTIER / 'results' / filename).open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    index = {tuple(row[k] for k in ('group', 'family', 'name', 'n', 'm')): row
             for row in rows}
    assert len(index) == len(rows) == 2855
    return index


def validate(name, n, m, archive, verifier):
    if name.startswith('experiments/'):
        text = (ROOT / name).read_text()
        header, *clauses = text.splitlines()
        assert header.split() == ['p', 'cnf', str(n), str(m)]
        rows = [list(map(int, line.split())) for line in clauses]
        assert len(rows) == m and all(row[-1] == 0 for row in rows)
        rows = [row[:-1] for row in rows]
        key = archive.extractfile(Path(name).stem + '.key').read().decode('ascii').strip()
        assert len(key) == n and set(key) <= {'0', '1'}
        check.check(n, rows, {'status': 'SAT', 'key': key})
        true_literals = {i if bit == '1' else -i for i, bit in enumerate(key, 1)}
        assert all(true_literals.intersection(row) for row in rows)
        return 'SAT', f'{m} clauses satisfied'

    h = int(name.removeprefix('php'))
    assert h in range(5, 9)
    variables, rows = families.pigeonhole(h)
    assert (variables, len(rows)) == (n, m)
    # Independently identify the long-clause pigeonhole encoding.
    pigeons = list(range(1, n + 1, h))
    assert n == h * (h + 1)
    expected = [tuple(range(i, i+h)) for i in pigeons]
    expected += [(-i-j, -k-j) for i, k in itertools.combinations(pigeons, 2)
                 for j in range(h)]
    assert Counter(rows) == Counter(expected)
    text = f'p cnf {n} {m}\n' + ''.join(' '.join(map(str, row)) + ' 0\n' for row in rows)
    proof = archive.extractfile(name + '.rup').read()
    assert proof.splitlines()[-1] == b'0'
    with tempfile.TemporaryDirectory() as tmp:
        cnf, rup = Path(tmp) / 'input.cnf', Path(tmp) / 'proof.rup'
        cnf.write_text(text)
        for evidence, valid in ((proof, True), (b'0\n', False)):
            rup.write_bytes(evidence)
            run = subprocess.run([verifier, str(cnf), str(rup), '-f', '-U'],
                                 capture_output=True, text=True)
            marker = 's VERIFIED' if valid else 's NOT VERIFIED'
            assert marker in run.stdout.splitlines(), run.stdout[-500:]
            if valid:
                assert run.returncode == 0
    return 'UNSAT', f'{len(proof.splitlines())} proof lines, negative control rejected'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--drat-trim', default='drat-trim')
    args = parser.parse_args()
    flags, runs = ledger('flagships.csv'), ledger('runs.csv')
    assert flags.keys() == runs.keys()
    archive = HERE / 'evidence.tar.xz'
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == '360daab2173f5b07613d323f68b5f5e53bb40031d056db0961a264517507c925'
    counts = Counter()
    with tarfile.open(archive, 'r:xz') as certs:
        for k, row in flags.items():
            assert row['frontier'] == runs[k]['frontier']
            labels = [row['Native-SCC'], row['Unified-SCC'], row['frontier']]
            assert len(set(labels) & {'SAT', 'UNSAT'}) <= 1
            for index, label in enumerate(labels):
                if label in ('SAT', 'UNSAT'):
                    source = 'flagships' if index < 2 else 'frontier-only'
                    break
            else:
                assert labels == ['NOT APPLICABLE', 'NOT APPLICABLE', 'UNKNOWN']
                source = 'supplement'
                label, message = validate(k[2], int(k[3]), int(k[4]), certs, args.drat_trim)
                print(k[2], label, message, flush=True)
            counts[source, label] += 1
    for source in ('flagships', 'frontier-only', 'supplement'):
        print(source, counts[source, 'SAT'], 'SAT', counts[source, 'UNSAT'], 'UNSAT')
    assert counts['supplement', 'SAT'] == 2 and counts['supplement', 'UNSAT'] == 4
    assert sum(counts.values()) == 2855
    print('Total:', sum(v for (_, label), v in counts.items() if label == 'SAT'),
          'SAT,', sum(v for (_, label), v in counts.items() if label == 'UNSAT'), 'UNSAT')


if __name__ == '__main__':
    main()
