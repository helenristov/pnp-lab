"""Create the offline interactive scorecard from the derived CSVs."""
import csv, json, argparse
from pathlib import Path
from locklab import HOME

def cast(x):
    if not x:return None
    try:return int(x)
    except ValueError:
        try:return float(x)
        except ValueError:return x

def render(base,out):
    data={}
    for name in ('scores','comparisons','work','trends'):
        with (base/(name+'.csv')).open() as f:
            data[name]=[{k:cast(x) for k,x in r.items()} for r in csv.DictReader(f)]
    cfg=json.loads((base/'system.json').read_text())
    data['runs']=cfg['rounds']
    html=(HOME/'report.template').read_text().replace('@@DATA@@',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
    cpus = len(cfg['cpus'])
    if cpus < 1:
        raise ValueError('No assigned CPUs')
    concurrency = ('One block ran at a time.' if cpus == 1 else
                   ('Nine' if cpus == 9 else str(cpus)) + ' blocks could run concurrently.')
    html = html.replace('@@CONCURRENCY@@', concurrency)
    html = html.replace('@@RUNWORD@@', 'run' if data['runs'] == 1 else 'runs')
    out.write_text(html,encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,default=HOME/'results')
    p.add_argument('--output',type=Path,default=HOME/'LockLab-Scaling.html')
    a=p.parse_args()
    render(a.base,a.output)
