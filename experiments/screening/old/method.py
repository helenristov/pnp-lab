"""Small command-line driver for NAE triples. All public decisions are checked."""
from algebra import solve,good,validate
from transfer import transfer
from itertools import combinations
import sys,json,pathlib

def baseline(n,f):
    validate(n,f)
    if len({tuple(sorted(pair)) for t in f for pair in combinations(t,2)})==3*len(f) and 2*len(f)>n*n//4:
        return 'UNSAT',None,dict(route='cut',count=0)
    status,count,x,layout=transfer(n,f)
    if status!='OPEN':
        return status,x,dict(route='transfer',count=count,order=layout[0],perm=layout[1])
    info,x,trace=solve(n,f)
    return info['result'],x,dict(route='product',info=info,trace=trace,count=None)

def structural(n,f):
    status,x,report=baseline(n,f)
    if status!='OPEN':return status,x,report
    import exceptions,near
    alt,y=exceptions.extend(n,f,report['trace'])
    if y is not None:
        report.update(route='exceptions',exception_check=alt)
        return 'SAT',y,report
    status,y,det=near.solve(n,f)
    if status!='OPEN':return status,y,dict(route='one swap',**det)
    report.update(exception_check=alt,nearscreen=det['screened'])
    return status,None,report

def decide(n,f):
    status,x,report=structural(n,f)
    if status!='OPEN':return status,x,report
    import distance
    y,moves=distance.descent(n,f,distance.center(n,report['trace']))
    x,log=distance.correct(n,f,y)
    report.update(descent_moves=moves,radius=distance.radius_limit(f),repair=log)
    if x is not None:
        report.update(route='local repair')
        return 'SAT',x,report
    return 'OPEN',None,report

def read(path):
    rows=[tuple(map(int,line.split())) for line in pathlib.Path(path).read_text().splitlines() if line.strip()]
    n,m=rows.pop(0)
    if len(rows)!=m:raise ValueError('Bad row count')
    return n,rows

def keystring(x):
    return None if x is None else ''.join(map(str,x))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    n,f=read(sys.argv[1])
    status,x,report=decide(n,f)
    print(status,'by',report['route'],'on',n,'groups and',len(f),'NAE triples')
    if report['count'] is not None:print('Exact keys',report['count'])
    if report['route']=='product':print(report['info'])
    if x:print('Checked key',keystring(x) if n<=180 else 'available in the optional JSON output')
    if len(sys.argv)>2:
        with open(sys.argv[2],'x') as dst:json.dump(dict(status=status,key=keystring(x),**report),dst)

