"""Replay the supplementary partial-overwrite experiment on 39 Note 07 stalls.

Run python partial.py --example-only for the five-dial test. The input comes
from the adjacent Note 07 directory. Pass --native on Linux to accelerate the
comparison and --jsonl for machine-readable case rows.

This experiment separates two questions. Can a bounded test prove a trial
preserves every key after overwrite? Does it do so before ordinary pair
search already produces a full key? The cost of the diagnostic scan after
the first success, old work and separate exact audits are not charged to
either simulated early-stop method. Calls have variable cost.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def scan(case):
    from instances import residual, uid
    from kernel import Kernel
    from probe import tails, refute, resume, key_for

    f = residual(case)
    solver = Kernel(f)

    @lru_cache(maxsize=None)
    def certified(d):
        # A surviving clause D must hold in every old key. Test G AND NOT D.
        # The three-level split budget starts afresh for each D.
        return refute(solver, tuple(-t for t in d), 3)

    # No exact models, pair labels, or saved key enters this loop.
    attempts = 0
    complete = 0
    first_full = None
    partial = []
    for i, j in combinations(solver.vs, 2):
        for pair in product((-i, i), (-j, j)):
            attempts += 1
            pivot, block = solver.call(pair)
            if pivot == -1:
                continue
            if pivot == 0:
                complete += 1
                if first_full is None:
                    first_full = (attempts, solver.calls, pair, key_for(case, block))
                continue
            if all(certified(d) for _, d in tails(f, block)):
                partial.append((attempts, solver.calls, tuple(sorted(block, key=abs))))

    assert first_full is not None  # property of the chosen 39 cases only
    before = bool(partial) and partial[0][0] < first_full[0]
    # A diagnostic counterfactual: ignore full hits, take the first certified
    # partial block and resume Note 07 repairs alone, without more pair trials.
    continued = None
    if partial:
        prefix = case['prefix'] + [list(partial[0][2])]
        continued = resume(dict(case, prefix=prefix), 'repair', 2)
    first_cost = partial[0][1] + continued['calls'] if before else first_full[1]
    first_status = continued['status'] if before else 'SAT'
    blocks = {v[2] for v in partial}

    # Independent exact replay after the entire proposal and decision phase.
    # Each cube describes all completions of its fixed positive/negative bits.
    from exact import cubes, masks
    rules = list(map(masks, f))
    models = list(cubes(f))
    assert models
    for block in blocks:
        p, q = masks(block)
        for pos, neg in models:
            new_pos, new_neg = (pos & ~q) | p, (neg & ~p) | q
            assert all(new_pos & a or new_neg & b for a, b in rules)

    return dict(name=uid(case), tries=attempts, hits=len(partial), distinct=len(blocks),
                full_hits=complete, before=before, first_full=first_full,
                after=continued['status'] if continued else None,
                early_cost=first_cost, early_status=first_status)


def init(path):
    sys.path.insert(0, str(path))


def parity_example():
    """One even triple and one odd triple, expressed as ordinary 3-SAT."""
    from instances import check_key
    from kernel import Kernel
    from probe import resume

    clauses = []
    for variables, parity in (((1, 2, 3), 0), ((3, 4, 5), 1)):
        for bits in product((0, 1), repeat=3):
            if sum(bits) % 2 != parity:
                # This OR clause rules out exactly one forbidden pattern.
                clauses.append(tuple(-t if bit else t for t, bit in zip(variables, bits)))
    keys = {''.join(x) for x in product('01', repeat=5) if check_key(''.join(x), clauses)}
    assert len(keys) == 8 and len(clauses) == 8
    assert all((int(x[0]) ^ int(x[1]) ^ int(x[2])) == 0 and
               (int(x[2]) ^ int(x[3]) ^ int(x[4])) == 1 for x in keys)
    case = dict(n=5, rows=clauses, prefix=[])
    repairs = resume(case, 'repair', 2)
    assert repairs['status'] == 'UNKNOWN' and not repairs['trace']
    solver = Kernel(clauses)
    for i, j in combinations(solver.vs, 2):
        for pair in product((i, -i), (j, -j)):
            assert solver.call(pair)[0] > 0
    assert solver.calls == 40
    valid = 0
    tested = 0
    for pattern in product('01-', repeat=5):
        if not 0 < pattern.count('-') < 5:
            continue  # Exclude the empty rewrite and a complete answer.
        tested += 1
        outputs = {''.join(x if b == '-' else b for x, b in zip(key, pattern)) for key in keys}
        valid += outputs <= keys
    assert tested == 210 and valid == 0
    # If a is one, flip a and b. If a is zero, leave the key unchanged.
    outputs = {'0' + str(int(key[0]) ^ int(key[1])) + key[2:] for key in keys}
    assert outputs == {key for key in keys if key[0] == '0'} and len(outputs) == 4
    print('Five-dial example passed. Eight keys, all 40 direct pair trials stall.')
    print('No fixed nonempty partial overwrite among 210 preserves validity for every key.')
    print('The conditional move preserves validity on all eight keys. It leaves', sorted(outputs))


def evaluate(workers, directory, detail, example_only, jsonl):
    init(directory)
    from instances import inputs, uid, OUT
    from kernel import LIB
    if not jsonl:
        print('Running with', 'the native accelerator' if LIB else 'portable Python', flush=True)
        parity_example()
    if example_only:
        return

    def records(name):
        with (OUT / name).open(encoding='utf-8') as stream:
            return {row['case']: row for row in map(json.loads, stream)}

    # Use only the branch and prior commitments to pick the 19 + 20 cases.
    prior = records('probes.jsonl')
    cases = []
    for case in inputs():
        trial = prior[uid(case)]['repair2']
        if trial['status'] == 'UNKNOWN' and trial['trace']:
            prefix = case['prefix'] + [t[2] for t in trial['trace']]
            cases.append(dict(case, prefix=prefix))
    assert len(cases) == 39
    if workers == 1:
        found = list(map(scan, cases))
    else:
        with ProcessPoolExecutor(workers, initializer=init, initargs=(directory,)) as pool:
            found = list(pool.map(scan, cases))

    # Only now compare against the published audit. Partial trials and distinct
    # blocks are different. The same inferred block can arise from many pairs.
    official = records('pairs.jsonl')
    assert set(official) == {r['name'] for r in found}
    for r in found:
        old = official[r['name']]
        assert r['tries'] == old['tried'] and r['full_hits'] == old['complete']
        assert r['hits'] <= old['exact_pairs_uncovered']
        assert [*r['first_full'][2], r['first_full'][3]] == old['first_full']
        if detail or jsonl:
            print(json.dumps(r, sort_keys=True))

    if jsonl:
        return
    for group in ('selected', 'fresh'):
        rows = [r for r in found if r['name'].startswith(group + '-')]
        audited = [official[r['name']]['exact_pairs_uncovered'] for r in rows]
        print('\nSample', group, 'with', len(rows), 'previously stalled locks')
        print('  Audited valid partial trials and locks', sum(audited), sum(map(bool, audited)))
        print('  Certified partial trials', sum(r['hits'] for r in rows))
        print('  Distinct blocks within locks', sum(r['distinct'] for r in rows))
        print('  Locks with a certified partial block', sum(bool(r['hits']) for r in rows))
        print('  First partial then repairs gave a key', sum(r['after']=='SAT' for r in rows))
        print('  Partial appeared before full key', sum(r['before'] for r in rows))
        print('  Two largest trial counts', sorted((r['hits'] for r in rows), reverse=True)[:2])
        print('  Ordinary pairs, calls through first key', sum(r['first_full'][0] for r in rows))
        print('  Check partial blocks too, calls through first result', sum(r['early_cost'] for r in rows))
        print('  Keys with partial checks enabled', sum(r['early_status']=='SAT' for r in rows))


def main():
    ap = argparse.ArgumentParser(description='Replay the partial-repair follow-up to Note 07.')
    ap.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--native', action='store_true')
    ap.add_argument('--example-only', action='store_true', help='Run only the five-dial test.')
    ap.add_argument('--detail', action='store_true', help='Include all case-by-case records.')
    ap.add_argument('--jsonl', action='store_true', help='Emit just the 39 records, one per line.')
    args = ap.parse_args()
    if args.example_only and args.jsonl:
        ap.error('Use --example-only or --jsonl separately.')
    if not __debug__ or args.workers < 1:
        ap.error('Use assertions and a positive worker count.')
    source = args.repo.resolve() / 'experiments' / 'proof-gaps'
    if not (source / 'probe.py').exists():
        ap.error('Run from the pnp-lab root or pass --repo /path/to/pnp-lab.')
    if args.native and (not sys.platform.startswith('linux') or not shutil.which('c++')):
        ap.error('Use Linux with c++ or omit --native.')
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for mod in ('instances', 'reference', 'kernel', 'probe', 'exact'):
            shutil.copy2(source / (mod + '.py'), work)
        shutil.copytree(source / 'inputs', work / 'inputs')
        (work / 'results').mkdir()
        for name in ('probes.jsonl', 'pairs.jsonl'):
            shutil.copy2(source / 'results' / name, work / 'results')
        if args.native:
            subprocess.run(['c++', '-std=c++17', '-O3', '-shared', '-fPIC',
                            str(source / 'fast.cpp'), '-o', str(work / 'fast.so')], check=True)
        evaluate(args.workers, work, args.detail, args.example_only, args.jsonl)


if __name__ == '__main__':
    main()
