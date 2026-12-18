"""Benchmark adapter for the archived Note 13 rewrite, with the unchanged Note 25 engine."""
from variants import build,locklab,check_key
import time
import bounds
locklab.FIELDS.extend(['pre_us','search_us','failed_nodes'])
class Adapter:
    def __init__(self):
        self.engine=build('matched')
    def solve(self,n,f,rewrite=True):
        start=time.perf_counter_ns()
        g,rep=bounds.rewrite(n,f) if rewrite else (f,None)
        mid=time.perf_counter_ns()
        r=self.engine.solve(n,g)
        if rewrite and r['status']=='SAT':
            r['key']=bounds.expand(n,r['key'],rep)
        if r['status']=='SAT':
            check_key(n,f,r['key'])
        stop=time.perf_counter_ns()
        return dict(status=r['status'],key=r['key'],ns=stop-start,prep_ns=mid-start,merges=n-len(set(map(abs,rep.values()))) if rep else 0,**r['work'])
