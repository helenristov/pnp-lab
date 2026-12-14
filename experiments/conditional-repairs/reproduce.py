"""Regenerate Note 08 without changing any published files."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CPP = {'all_guards': 'all-guards.txt', 'quotient': 'quotient.txt'}


def run(*args, target=None):
    print('Running', *args, flush=True)
    result = subprocess.run(args, cwd=HERE, check=True, encoding='utf-8',
                            stdout=subprocess.PIPE if target else None)
    if target:
        target.write_text(result.stdout, encoding='utf-8')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--native', action='store_true', help='Enable compiled P2 and both C++ audits.')
    cli.add_argument('--workers', type=int, default=4)
    args = cli.parse_args()
    if not __debug__ or args.workers < 1:
        cli.error('Enable assertions and use a positive worker count.')
    if args.native and (not sys.platform.startswith('linux') or not shutil.which('c++')):
        cli.error('--native requires Linux or WSL with a C++17 compiler.')
    py = [sys.executable, '-B', '-X', 'utf8']
    with TemporaryDirectory(prefix='conditional-repairs-') as d:
        tmp = Path(d)
        out = tmp / 'results'
        out.mkdir()
        common = ['--out', str(out), '--repo', str(REPO)]
        if args.native:
            common.append('--native')
        else:
            print('Skipping two all-size C++ audits. Testing up to two guards plus the three-guard certificate.')
        for script, name in [('demo', 'demo.txt'), ('verify27', 'verifier.txt'),
                             ('grids', 'grid-audit.json'), ('audit_masks', 'masks.json')]:
            run(*py, script + '.py', target=out / name)
        flags = ['--native'] if args.native else []
        run(*py, 'partial.py', '--jsonl', '--workers', str(args.workers), *flags, target=out/'partial.jsonl')
        run(*py, 'keep_keys.py', *common, '--workers', str(args.workers))
        run(*py, 'stress.py', *common)
        run(*py, 'study.py', *common, '--workers', str(args.workers))
        run(*py, 'validate.py', '--repo', str(REPO), '--results', str(out), target=out/'verified.txt')
        if args.native:
            for program, name in CPP.items():
                binary = str(tmp / program)
                run('c++', '-O3', '-std=c++17', program + '.cpp', '-o', binary)
                run(binary, target=out / name)
        want = {p.name for p in (HERE / 'final').iterdir() if p.is_file()}
        if not args.native:
            want.difference_update(CPP.values())
        have = {p.name for p in out.iterdir()}
        assert want == have, want ^ have
        for name in sorted(want):
            assert (HERE/'final'/name).read_text(encoding='utf-8') == (out/name).read_text(encoding='utf-8'), name
        print(f'Note 08 matched {len(want)} regenerated files.')


if __name__ == '__main__':
    main()
