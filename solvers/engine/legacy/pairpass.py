"""Post-hoc AIM experiment: a root-only variant of Note 5 pair probing.
A proved failed conjunction (x=a AND y=b) implies a binary clause. All
learned clauses are consequences of the full root problem. No branch-local
information is exported. A failed proof test never closes a branch.
"""
from bridge import compile_arm
import build
PASS=r'''
        if(mode==COMBINED && eq.empty() && f.size()*2<=5u*pop(used)) {
            int budget=4096;
            for(int pass=0;pass<8 && budget>0;++pass) {
                int start=budget;
                bool progress=false;
                for(B p=used&~initial.k;p && budget>0;p&=p-1) {
                    B x=first(p);
                    if(initial.k&x)continue;
                    for(B u:{B(0),x}) {
                        State s=initial;
                        if(!extend(s,x,u)) {
                            if(!extend(initial,x,x^u,true))return false;
                            if(found)return true;
                            progress=true;break;
                        }
                        // When y is already forced after x, no pair trial is needed.
                        for(B h=(p&(p-1))&~s.k;h && budget>0;h&=h-1) {
                            B y=first(h);
                            State left=s,right=s;
                            bool zero=extend(left,y,0), one=extend(right,y,y);
                            if(!zero && !one) {
                                if(!extend(initial,x,x^u,true))return false;
                                if(found)return true;
                                progress=true;break;
                            }
                            if(zero!=one) {
                                add({x|y,u|(zero?y:B(0))});
                                --budget;
                            }
                        }
                        if(initial.k&x)break;
                    }
                }
                if(!progress && budget==start)break;
            }
        }
'''
def trial(repo):
    import bridge
    prior=bridge.source
    def generate(cpp,name):
        code=prior(cpp,'bridge_single')
        marker='        return search(initial,0);'
        assert code.count(marker)==1
        return code.replace(marker,PASS+marker)
    bridge.source=generate
    try:return compile_arm(repo,'pairs')
    finally:bridge.source=prior
if __name__=='__main__':
    import sys,json
    s=trial(sys.argv[1]);print(json.dumps(s.solver.solve(*s.module.read(sys.argv[2]),trace=True),indent=2))
