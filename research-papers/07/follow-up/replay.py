"""Recheck the extension, the input snapshot and its recorded implementation evidence."""
from pathlib import Path
import sys,hashlib,json,re,subprocess,shutil,argparse
from zipfile import ZipFile
from tempfile import TemporaryDirectory
HERE=Path(__file__).resolve().parent
KIT=HERE/'LockLab-07-Review-Package.zip'
def check(ok,label):
    if not ok: raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def same(p,q):check(p.read_bytes()==q.read_bytes(),str(p)+' differs from '+str(q))
def verify():
    for line in (HERE/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1)
        check(sha((HERE/path).read_bytes())==digest,path)
    check(sha(KIT.read_bytes())=='b5bd019a14c707b60006a9abd26ed62b6595d311165e3d9fdadc59c0ac06ea33','review kit')
    with ZipFile(KIT) as z:
        base=z.read('LockLab07/LockLab07Execution/LockLab07Execution.v')
        prior_log=z.read('LockLab07/LockLab07Execution/results/coq.log')
    check(sha(base)=='1f9a475ac48376c047c61e2dccbb5cd8653d141e49557414e9164bcdf4099165','base')
    body=base+b''.join((HERE/f).read_bytes() for f in ('EngineCriterion.v','WatchRefinement.v'))
    check(body==(HERE/'Checked.v').read_bytes(),'combined unit')
    check(not re.search(rb'\b(Admitted|admit|Axioms?|Conjecture|Abort|Parameters?)\b',body),'unexpected placeholder')
    check(len(re.findall(rb'(?m)^Print Assumptions ',body))==271,'report requests')
    log=(HERE/'verified.log').read_bytes()
    check(log.startswith(prior_log) and log.count(b'Closed under the global context')==271,'archived Coq replay')
    check(log.count(b'[Error]')==0 and b'Axioms:' not in log,'proof error')
    print('Package digests and proof assembly match. The first 257 reports are unchanged.',flush=True)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['inspect','coq','word','live','public','all'])
    ap.add_argument('--checker',type=Path)
    args=ap.parse_args()
    verify()
    if args.mode=='inspect':return
    with TemporaryDirectory() as tmp:
        out=Path(tmp)
        if args.mode in ('coq','all'):
            check(args.checker is not None,'Use --checker with the installed jscoq executable')
            exe=args.checker.absolute()
            check(subprocess.check_output([exe,'--version'],text=True).strip()=='0.17.1','expected jsCoq 0.17.1')
            shutil.copyfile(HERE/'Checked.v',out/'Checked.v')
            result=subprocess.run(['node','--max-old-space-size=6400','--stack-size=4096',exe,'run','-l','Checked.v'],cwd=out,capture_output=True)
            log=result.stdout+result.stderr
            check(result.returncode==0,log[-700:].decode(errors='replace'))
            check(log==(HERE/'verified.log').read_bytes(),'Coq reports differ')
            print('Coq passed. All 271 dependency reports match.',flush=True)
        with ZipFile(KIT) as z:
            snap=out/'LockLab-Repair-Verification-Source.zip'
            snap.write_bytes(z.read('LockLab07/'+snap.name))
        check(sha(snap.read_bytes())=='d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0','solver snapshot')
        runs=[
           ('word','word/watches.py',snap,'word/results','word'),
           ('live','live/watch_live.py',snap,'live/watch_live.json','live.json'),
           ('public','audit.py',KIT,'evidence','calls'),
           ('public','audit.py',KIT,'controls','tuples')]
        for mode,script,source,ref,name in runs:
            if args.mode not in (mode,'all'):continue
            target=out/name
            subprocess.run([sys.executable,'-IBS',HERE/script,source,target]+(['--tuples'] if name=='tuples' else []),check=True)
            archived=HERE/ref
            if archived.is_file():same(target,archived)
            else:
                check(sorted(p.name for p in target.iterdir())==sorted(p.name for p in archived.iterdir()),mode+' files')
                for p in archived.iterdir():same(target/p.name,p)
            print(mode,'results reproduced',flush=True)
if __name__=='__main__':main()
