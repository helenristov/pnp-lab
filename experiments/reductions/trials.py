"""Experiments on recovered groups only. The raw lifts have a separate driver."""
from families import *
from itertools import product
import algebra
import transfer
import check
from method import baseline as decide,keystring
from storage import ROOT,pack,writecsv,unpack
import sys,copy,math
from collections import defaultdict
from pathlib import Path

def structures(dest):
    rows=[]
    for h in (1,2,4,8,16,32,64,128,256,512):
        for r in range(4 if h<=32 else 1):
            seed=2102000+h+1000*r
            for mode in (('plain','first','both') if h<=16 else ('both',)):
                n=96*h;F=scrambled(n,weave(h,seed,mode),seed+700)
                regular(n,F)
                if h<=32:
                    whole,keys=algebra.exact_one(n,F,10)
                    prior=algebra.old_color(n,F)
                else:
                    whole=dict(consistent='',d='',hits='',tries='');prior=''
                info,x,t=algebra.solve(n,F)
                assert x and info['max_d']==2 and info['tries']==4*h and info['options']==3*h
                assert info['blocks']==8*h and info['components']==h
                check.check_product(n,F,t,x)
                minimum=check.check_wide(n,F,t) if mode=='both' else ''
                if mode=='both' and h<=32:
                    assert whole['consistent']==False and prior=='OPEN'
                if mode=='first':
                    assert whole['hits'] and prior=='OPEN'
                if mode=='both' and r==0:
                    pack(dest/f'products/blocks-{h}.json.gz',dict(seed=seed,trace=t,key=keystring(x)))
                rows.append(dict(h=h,n=n,m=len(F),seed=seed,mode=mode,**info,old_color=prior,
                                 whole_consistent=whole['consistent'],whole_d=whole['d'],
                                 whole_tries=whole['tries'],whole_hits=whole['hits'],
                                 guaranteed_at_least=minimum,sha256=digest(n,F)))
        print('Product series',h,flush=True)
    writecsv(dest/'products.csv',rows)

def ringtests(dest):
    rows=[];keys={}
    ks=list(range(7,33))+[48,81,128,256,512,1024]
    for j,kind in enumerate(['straight','swap','turn']):
        for k in ks:
            if k>128 and kind!='turn':continue
            n=3*k;seed=2110000+k*3+j
            F=scrambled(n,cylinder(k,kind),seed);regular(n,F)
            decision,c,x,(o,p)=transfer.transfer(n,F)
            assert decision==('SAT' if c else 'UNSAT')
            if x:assert check.valid(F,x)
            if k<=10:assert c==check.brute(n,F)
            if k<=32:
                color=algebra.old_color(n,F)
                whole=algebra.exact_one(n,F,12)[0]['consistent']
                prod=algebra.solve(n,F)[0]['result']
                if kind=='turn':assert not whole and color=='OPEN'
            else:color=whole=prod=''
            name=kind+'-'+str(k)
            keys[name]=dict(key=keystring(x),order=o,rotation=p)
            rows.append(dict(kind=kind,k=k,n=n,m=len(F),seed=seed,keys=c,decision=decision,
                             whole_consistent=whole,color=color,product=prod,sha256=digest(n,F)))
    print('Transfer tests',len(rows),flush=True)
    values=check.check_transfer(max(ks),ks)
    for r in rows:
        assert values[r['k']][['straight','swap','turn'].index(r['kind'])]==r['keys']
    writecsv(dest/'transfer.csv',rows)
    pack(dest/'rings.json.gz',keys)
    # Short cycles and exits giving the all-k lower bound from k=8.
    a=(1,1,6);start=transfer.ix[a];end=transfer.action((1,2,0))[start]
    out={}
    for k in (5,8,9,10,11,12):
        dests=start if k==5 else end
        def witness(s,j,path):
            if not j:
                if s==dests:yield path
            else:
                for v in transfer.step[s]:yield from witness(v,j-1,path+[transfer.states[v][-1]])
        if k==5:out[k]=list(witness(start,k,[]))
        else:out[k]=next(witness(start,k,[]))
    assert len(out[5])==6
    (dest/'paths.txt').write_text('Start 1 1 6. Return in 5 steps or end at 4 4 3.\n'+
        '\n'.join(f'{k} {v}' for k,v in out.items())+'\n')

def controls(dest):
    rows=[];records={}
    for n in (24,36,48,72,96,120):
        for j in range(24):
            s=2120000+n*100+j
            F,k=randomized(n,s)
            status,x,log=decide(n,F)
            ref,y,used=check.reference(n,F,20000)
            assert not x or check.valid(F,x)
            if status!='OPEN' and ref!='OPEN':assert status==ref
            info=log.get('info',{})
            rows.append(dict(n=n,seed=s,accepted=k,answer=status,route=log['route'],reason=info.get('reason'),
                             ref=ref,nodes=used,sha256=digest(n,F)))
            records[str(s)]=[keystring(x),keystring(y)]
    print('Controls',Counter(row['answer'] for row in rows),Counter(row['ref'] for row in rows),flush=True)
    writecsv(dest/'controls.csv',rows);pack(dest/'control-keys.json.gz',records)

def perturbation(dest):
    # Swap same-valued dial occurrences, preserving a checked key, degrees and pair uniqueness.
    rows=[];keys={}
    for kind in ('turn','weave'):
        n,F=(81,cycle(27)) if kind=='turn' else (384,weave(4,2102004))
        a,x,_=decide(n,F)
        assert a=='SAT' and check.valid(F,x)
        keys[kind]=keystring(x)
        for j in range(48):
            seed=2150000+j
            rng=Random(seed);G=list(F)
            for _ in range(10000):
                i,y=rng.sample(range(len(F)),2)
                u,v=rng.randrange(3),rng.randrange(3)
                e,d=list(F[i]),list(F[y])
                if e[u] in d or d[v] in e or x[e[u]]!=x[d[v]]:continue
                e[u],d[v]=d[v],e[u];G[i]=tuple(e);G[y]=tuple(d)
                try:regular(n,G)
                except AssertionError:
                    G[i]=F[i];G[y]=F[y];continue
                break
            else:raise RuntimeError('no qualified exchange')
            assert check.valid(G,x) and set(map(frozenset,F))!=set(map(frozenset,G))
            G=scrambled(n,G,seed+300)
            status,z,log=decide(n,G)
            assert status!='UNSAT'
            if z:assert check.valid(G,z)
            rows.append(dict(family=kind,n=n,seed=seed,row1=i,slot1=u,row2=y,slot2=v,answer=status,
                             route=log['route'],reason=log.get('info',{}).get('reason'),sha256=digest(n,G)))
            keys[kind+'-'+str(seed)]=keystring(z)
    writecsv(dest/'swap.csv',rows);pack(dest/'swap-keys.json.gz',keys)
    print('Swaps',Counter((r['family'],r['answer']) for r in rows),flush=True)

def unit(dest):
    r=Random(2152001)
    rank=check.localrank()
    total=0;rejected=0
    for n in range(3,10):
        pool=list(combinations(range(n),3))
        for j in range(40):
            F=r.sample(pool,r.randint(1,min(len(pool),2*n)))
            keys={t for t in product((0,1),repeat=n) if all(sum(t[i] for i in a)==1 for a in F)}
            assert keys==set(map(tuple,algebra.exact_one(n,F,12)[1]))
            check_color=any(all(len({v[i] for i in a})==3 for a in F) for v in product((0,1,2),repeat=n))
            assert (algebra.old_color(n,F,1000000)=='SAT')==check_color
            status,x,info=decide(n,F)
            if x:assert check.valid(F,x)
            if status=='UNSAT':assert check.brute(n,F)==0
            total+=1
    f=weave(4,22);log,x,cert=algebra.solve(384,f)
    check.check_product(384,f,cert,x)
    for i in range(3):
        z,t=x.copy(),copy.deepcopy(cert)
        if i==0:z[0]^=1
        if i==1:t['parts'][0]['options'][t['chosen'][0]]['flips']=[]
        if i==2:t['allowed'][0]=[]
        try:check.check_product(384,f,t,z)
        except AssertionError:rejected+=1
        else:raise AssertionError('tamper detection failed')
    (dest/'checks.txt').write_text(f'{total} small systems checked against direct enumeration for exact one and three colors.\n{rejected} altered products rejected.\nInternal 12-column matrix has rank 10 modulo three.\n'+'\n'.join(''.join(map(str,line)) for line in rank)+'\n')

def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    unit(dest);controls(dest);perturbation(dest);structures(dest);ringtests(dest)
    print('Group checks complete.',flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))

