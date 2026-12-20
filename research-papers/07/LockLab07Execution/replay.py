"""Paper 07 execution audit. See README.md for the recorded environment."""
import argparse,ctypes as ct,hashlib,importlib.util,io,json,os,re,shutil,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
REV="476670a17efd81ee4e2e1e8d944432db8da66141"
ZIP="d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0"
BASE="9c2b6c70c4765fffe3159713d0b8a76d2b64b123c4614a533c127dec5f00aabe"
MODULES=["api","loader","solve","python","rank","repair","stack","extract","observe"]
SOURCES=['LockLab07Correspondence.v', 'python/Python.v', 'loader/Loader.v', 'extract/Extract.v', 'rank/Rank.v', 'repair/Repair.v', 'stack/Stack.v', 'adapter/Adapter.v', 'solve/Solve.v', 'Bridge.v']

def require(test,why):
    if not test: raise RuntimeError(why)
def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,o): p.write_text(json.dumps(o,sort_keys=True,indent=2)+"\n")
def collect_sources():
    require(sha((HERE/SOURCES[0]).read_bytes())==BASE,"prior checked model differs")
    for fragment in ["api/Api.v","search/Search.v"]:
        require((HERE/fragment).read_bytes() in (HERE/SOURCES[0]).read_bytes(),"fragment "+fragment)
    return b"".join((HERE/p).read_bytes() for p in SOURCES)

def source_checks(archive,out):
    require(collect_sources()==(HERE/"LockLab07Execution.v").read_bytes(),"assembly mismatch")
    raw=archive.read_bytes()
    require(sha(raw)==ZIP,"Unexpected source archive")
    z=ct.CDLL('libz3.so.4')
    z.Z3_get_full_version.restype=ct.c_char_p
    results={"commit":REV,"input_sha256":ZIP,"z3":z.Z3_get_full_version().decode(),
             "python":sys.version.split()[0],
             "g++":subprocess.check_output(["g++","--version"],text=True).splitlines()[0]}
    with TemporaryDirectory() as temp:
        root=Path(temp)
        with ZipFile(io.BytesIO(raw)) as zf:
            zf.extractall(root)
        for m in MODULES:
            dest=out/m
            dest.mkdir()
            checker=HERE/m/(m+".py")
            driver="""import json,runpy,sys
from pathlib import Path
module,root,out=map(Path,sys.argv[1:])
res=runpy.run_path(str(module))['run'](root,out)
if not isinstance(res,dict) or not res:raise RuntimeError(str(module))
(out/'outcome.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\\n')
"""
            subprocess.run([sys.executable,'-IBS','-c',driver,str(checker),str(root),str(dest)],check=True)
            results[m]=json.loads((dest/'outcome.json').read_text())
            print("PASS",m,flush=True)
    results["proof_sources"]={p:sha((HERE/p).read_bytes()) for p in SOURCES}
    save(out/"source.json",results)
    return results

def coq_checks(coq,out):
    data=collect_sources()
    require(data==(HERE/"LockLab07Execution.v").read_bytes(),"assembly mismatch")
    book=data.decode()
    require(not re.search(r"\b(Admitted|admit|Axioms?|Conjecture|Abort|Parameter|Parameters)\b",book),"escape")
    deps=re.findall(r"(?m)^Print Assumptions (\w+)\.",book)
    require(len(deps)==257 and deps[-2:]==["projected","no_false_unsat"] and deps[186:188]==["correspondence","sound_after_decline"] and "no_false_unsat" in deps,"missing dependency statements")
    exe=shutil.which(str(coq))
    require(exe,"Pass the Coq checker executable with --coq")
    exe=str(Path(exe).absolute())
    version=subprocess.check_output([exe,"--version"],text=True,stderr=subprocess.STDOUT).strip()
    with TemporaryDirectory() as temp:
        unit="LockLab07Execution.v"
        (Path(temp)/unit).write_bytes(data)
        cmd=["node","--max-old-space-size=6400","--stack-size=4096",exe,"run","-l",unit] if Path(exe).name in ("jscoq","cli.cjs") else [exe,"-q",unit]
        p=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,timeout=2100)
        log=p.stdout+p.stderr
        (out/"coq.log").write_text(log)
        require(p.returncode==0,log[-1500:])
        require(log.count("Closed under the global context")==len(deps),"open dependencies")
    record={"checker":version,"combined_sha256":sha(data),"audited":deps,
            "reports":len(deps),"theorems_and_lemmas":len(re.findall(r"(?m)^(?:Lemma|Theorem) ",book))}
    save(out/"coq.json",record)
    print("PASS Coq",record["reports"],"assumption reports",flush=True)
    return record

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,help="Pinned, unopened Paper 06 source archive")
    p.add_argument("--coq",default="coqc")
    p.add_argument("--out",type=Path,default=Path("new-results"))
    p.add_argument("--mode",choices=("all","source","coq"),default="all")
    args=p.parse_args()
    if args.mode!="coq" and args.source is None:p.error("Supply --source or select --mode coq")
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    if args.mode!="coq":source_checks(args.source.resolve(),out)
    if args.mode!="source":coq_checks(args.coq,out)
    print("Replay complete",args.mode)
if __name__=="__main__":main()
