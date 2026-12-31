"""Verify the manifest, rerun tests and compare the outputs. Python 3.10+."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import math
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_manifest():
    entries=(ROOT/'SHA256SUMS').read_text().splitlines()
    files=set()
    for line in entries:
        h,name=line.split("  ",1)
        target=(ROOT/name).resolve()
        if not target.is_relative_to(ROOT) or digest(target)!=h:
            raise SystemExit("Manifest verification failed for "+name)
        files.add(name)
    for name in ('LockLab-15.pdf','LockLab-15.tex','LockLab-15-Audit.pdf','LockLab-15-Audit.tex','Verify.py','README.md'):
        if name not in files:raise SystemExit('Missing manifest entry for '+name)
    for file in (ROOT/'checks').iterdir():
        if file.suffix in ('.py','.txt') and file.relative_to(ROOT).as_posix() not in files:
            raise SystemExit('Unlisted test file '+file.name)
    print('Verified',len(entries),'SHA-256 entries.',flush=True)

def run(path):
    process=subprocess.run([sys.executable,'-I','-B',str(path)],cwd=path.parent,capture_output=True,text=True)
    if process.returncode:raise RuntimeError(path.name+' failed\n'+process.stderr)
    expected=path.with_suffix('.txt').read_text().splitlines()
    observed=process.stdout.splitlines()
    if expected==observed:return 'PASS  '+path.name+'  exact output'
    if path.stem in ('checks13','checks14') and len(expected)==len(observed):
        # Legacy checks print floats supplied by libm. Ignore only tiny rounding differences.
        def same(a,b):
            if a==b:return True
            if '.' not in a and 'e-' not in a:return False
            try:return math.isclose(float(a),float(b),rel_tol=1e-13,abs_tol=0)
            except ValueError:return False
        if all(len(a.split())==len(b.split()) and all(same(x,y) for x,y in zip(a.split(),b.split())) for a,b in zip(expected,observed)):
            return 'PASS  '+path.name+'  legacy floating-point tolerance'
    raise RuntimeError(path.name+' output differs\n'+process.stdout)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--manifest-only',action='store_true')
    args=parser.parse_args()
    if sys.version_info<(3,10):parser.error('Python 3.10 or later required')
    check_manifest()
    if args.manifest_only:return
    tests=sorted((ROOT/'checks').glob('*.py'))
    if len(tests)!=9:raise SystemExit('Expected nine scripts')
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for msg in pool.map(run,tests):print(msg,flush=True)
    print("All nine finite checks passed. This is not a formal verification of the theorems.")
if __name__=='__main__':main()
