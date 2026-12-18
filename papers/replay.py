from candidate import candidate
from fast import *
import time,json,os,csv,signal,random,gzip,sys,traceback
from pysat.solvers import Glucose42,Minisat22
modes=['Wide','Fast','MiniSat22','Glucose42']
def call(n,f,m):
 rd,wr=os.pipe();pid=os.fork()
 if pid==0:
    try:
        os.close(rd)
        gc.enable()
        signal.signal(signal.SIGPROF,signal.SIG_DFL)
        signal.setitimer(signal.ITIMER_PROF,1)
        t=time.perf_counter_ns()
        if m in ('MiniSat22','Glucose42'):
            with (Minisat22 if m=='MiniSat22' else Glucose42)(bootstrap_with=f) as solver:
                sat=solver.solve()
                if sat:
                    positive=set(solver.get_model())
                    key=''.join('1' if i in positive else '0' for i in range(1,n+1))
                    check_key(n,f,key)
                dt=time.perf_counter_ns()-t
                ans=['SAT' if sat else 'UNSAT',dt,'','',solver.accum_stats()['decisions']]
        else:
            use=False
            r=fast.solve(n,f) if m=='Fast' else wide.solve(n,f)
            dt=time.perf_counter_ns()-t
            ans=[r['status'],dt,int(use),r['splits'],'']
        signal.setitimer(signal.ITIMER_PROF,0)
        os.write(wr,json.dumps(ans).encode())
        os._exit(0)
    except BaseException:
        traceback.print_exc();os._exit(1)
 os.close(wr);buf=os.read(rd,4096);os.close(rd)
 code=os.waitstatus_to_exitcode(os.waitpid(pid,0)[1])
 if code==-signal.SIGPROF:return ['timeout',2000000000,'','','']
 assert code==0,code
 ans=json.loads(buf)
 return ans
def worker(cpu,items):
 os.sched_setaffinity(0,{cpu})
 with open(f'followup/worker{cpu}.csv','w') as fp:
    w=csv.writer(fp);w.writerow('group id label rep mode status ns rewrite splits decisions'.split())
    for group,k,n,f,label in items:
        for rep in range(3):
            order=modes.copy();random.Random('repeat'+str(rep)+k).shuffle(order)
            for m in order:
                row=call(n,f,m)
                w.writerow([group,k,label,rep,m,*row])
                if row[0] not in (label,'timeout'):print('MISMATCH',k,label,m,row,flush=True)
        fp.flush()
if __name__=='__main__':
 import gc
 gc.disable()
 base=Adapter();fast=Fast(base);wide=candidate()
 data=json.load(gzip.open('followup/inputs.gz'))
 random.Random(332117).shuffle(data)
 cpus=sorted(os.sched_getaffinity(0))[:7]
 gc.collect();gc.freeze()
 children=[]
 for i,cpu in enumerate(cpus):
    pid=os.fork()
    if not pid:
        worker(cpu,data[i::len(cpus)]);os._exit(0)
    children.append(pid)
 codes=[os.waitpid(p,0)[1] for p in children]
 assert not any(codes),codes
