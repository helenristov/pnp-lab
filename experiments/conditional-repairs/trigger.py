"""Touch just a target and, if needed, one extra literal of the endangered clause.
The solver only uses bounded propagation to disprove potential counterexamples.
"""
from conditional import affected

def repair(k, only=None):
    cache={}
    first=0
    def impossible(a):
        nonlocal first
        aa=tuple(sorted(set(a),key=lambda x:(abs(x),x)))
        if any(-x in aa for x in aa): return True
        if aa not in cache:
            v,_=k.call(aa)
            if not first and v==0: first=k.calls
            cache[aa]=v<0
        return cache[aa]
    def info():
        return dict(calls=k.calls,first_hit=first)
    for t in ([only] if only is not None else [a for i in k.vs for a in (-i,i)]):
        rules=[]
        for clause in k.f:
            if -t not in clause: continue
            d=tuple(x for x in clause if x!=-t)
            a=(-t,)+tuple(-x for x in d)
            if impossible(a):
                rules.append([list(d),0])
                continue
            for u in d:
                if all(impossible(a+tuple(-x for x in rest))
                       for rest in affected(k.f,{t,u})):
                    rules.append([list(d),u])
                    break
            else:
                break
        else:
            return dict(target=t,rules=rules),info()
    return None,info()
