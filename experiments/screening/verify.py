"""Fresh finite checks, construction and counterfamily. No third-party modules."""
from itertools import product,combinations
from data import *
from solve import solve,evaluate,finish,read
from residual import bit
from screen import scores,transform
from cube import discover,check,template,covers
from families import plane,serialize
import check as prev
import copy

def valid(F,x):
    return all({x[i],x[j],x[k]}=={0,1} for i,j,k in F)

def unit():
    rng=Random(224110)
    sat=0;unsat=0
    for trial in range(1200):
        n=rng.randrange(3,10)
        rows=list(combinations(range(n),3));rng.shuffle(rows)
        f=rows[:rng.randint(1,min(len(rows),2*n))]
        m=[rng.choice([-1,1])*rng.randint(1,n) for _ in range(n)]
        if trial%2:m=[(j+1)*rng.choice([-1,1]) for j in range(n)]
        # Test the complete signed residual procedure against direct truth tables.
        true=any(valid(f,[bit(i,t) for i in m]) for t in product([0,1],repeat=n+1))
        st,log=evaluate(n,f,m)
        x,_=finish(n,f,m,st,log,limit=n)
        assert (x is not None)==true
        if x:
            assert valid(f,x);sat+=1
            for i in range(n):
                for j in range(i):
                    if abs(m[i])==abs(m[j]):assert (x[i]^x[j])==int(m[i]!=m[j])
        else:unsat+=1
        x,z=solve(n,f)
        assert (x is not None and valid(f,x)) or (x is None and z['status']=='OPEN')
    assert prev.localrank()
    for n,F in [(9,plane()),(7,[(i,(i+1)%7,(i+3)%7) for i in range(7)])]:
        assert not any(valid(F,y) for y in product([0,1],repeat=n))
        assert solve(n,F)[1]['status']=='OPEN'
    return [f'1200 direct signed substitution checks, {sat} feasible and {unsat} infeasible.',
            'All affirmative results passed the original triples. Two impossible examples gave OPEN.',
            'Independent 12-column rank check passed.']

def example():
    n,F=read(ROOT/'old/weave-32.nae')
    p=discover(n,F);s=template(p)
    assert check(n,F,p) and covers(F,s) and s.count('*')==960
    q=copy.deepcopy(p);q['guards'].pop()
    assert not check(n,F,q)
    q=copy.deepcopy(p);q['kind'][0]=(q['kind'][0]+1)%3
    assert not check(n,F,q)
    return ['The 960-star certificate passed. Two deliberately damaged certificates were rejected.']

def blind(n):
    shifts=(0,1,3,7)
    return [(i,n+(i+j)%n,2*n+(i+2*j)%n) for i in range(n) for j in shifts]

def run(dest):
    msg=unit()+example()
    for L in [17,31,47,97,257]:
        f=blind(L);n=L*3;regular(n,f)
        y,z=solve(n,f)
        assert valid(f,[1]*L+[0]*2*L) and set(scores(n,f))=={0} and y is None
        assert all(log['q']==L for log in z['attempts'])
        msg.append(f'Shift example, n = {n}, score zero on all rows, cover {L}, OPEN, known key checked.')
        if L==97:(dest/'no-support.nae').write_bytes(serialize(n,f))
    clean=[]
    for h in (1,2,4,8,16,32,64,128,256,512):
        seed=25000000+h;n=96*h;f=scrambled(n,weave(h,seed),seed+1)
        st,b=transform(n,f)
        assert all(keep==(len({b['owner'][v] for v in t})==1) for keep,t in zip(b['selected'],f))
        assert st['blocks']==h*8 and st['largest']==12 and st['max_d']==1
        cert=discover(n,f)
        assert cert and check(n,f,cert)
        s=template(cert);assert covers(f,s) and s.count('*')==30*h
        x,log=solve(n,f);assert x and valid(f,x)
        clean.append(dict(h=h,seed=seed,n=n,m=len(f),free=s.count('*'),fixed=n-s.count('*'),blocks=st['blocks'],route=log['route'],sha256=digest(n,f)))
    writecsv(dest/'clean.csv',clean)
    (dest/'checks.txt').write_text('\n'.join(msg)+'\n')
    print(*msg,sep='\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))
