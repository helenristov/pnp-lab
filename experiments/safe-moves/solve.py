"""Convenience driver for the Note 17 partial solver, without reference answers."""
import argparse,json,tempfile
from engine import Path,compile_tool,generate
from cnf import read
from verify import finish
from odd import solve as try_parity


def run():
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('formula',type=Path)
    p.add_argument('--stage',type=int,choices=range(5),default=4)
    p.add_argument('--proof',type=Path,help='Write the local rewrite sequence for verify.py')
    p.add_argument('--also-parity',action='store_true',help='Run the separate parity-key test on the same input')
    opt=p.parse_args()
    n,f=read(opt.formula)
    with tempfile.TemporaryDirectory() as d:
        exe=compile_tool(Path(d)/'rewrite')
        rec=generate(exe,[(n,f)],opt.stage)[0]
    result=finish(n,f,rec,scalar=True)
    if opt.proof:
        with opt.proof.open('x') as output:json.dump(rec,output)
    if opt.also_parity:
        key=try_parity(n,f)
        assert result['answer']!='UNSAT' or key['answer']=='OPEN'
        print(json.dumps(dict(local_and_table=result,parity_only=key),indent=2))
    else:print(json.dumps(result,indent=2))


if __name__=='__main__':run()
