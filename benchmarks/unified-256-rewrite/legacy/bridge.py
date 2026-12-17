"""One width-limited resolution step followed by the original parity engine."""
from build import source as original_source, VARIANTS
import build
RULE=r'''
        // A binary (p OR v) and a triple (!p OR a OR b) imply
        // (v OR a OR b). Check for the three other forbidden words
        // of the same parity before adding the resulting XOR.
        if(mode==COMBINED) {
            int allowance=4096;
            for(const auto bin:f) {
                if(pop(bin.m)!=2)continue;
                for(B m=bin.m;m && allowance>0;m&=m-1) {
                    B pivot=first(m);
                    for(const auto tr:watch[2*low(pivot)+!bool(pivot&bin.bad)]) {
                        if(--allowance<0)break;
                        if(pop(tr.m)!=3 || (bin.m&tr.m)!=pivot)continue;
                        B mask=bin.m^tr.m, bad=(bin.bad|tr.bad)&mask;
                        auto it=std::lower_bound(triples.begin(),triples.end(),mask,
                            [](Clause c,B target){return c.m<target;});
                        B a=first(mask), b=first(mask^a);
                        unsigned seen=0;
                        for(;it!=triples.end() && it->m==mask;++it) {
                            B delta=it->bad^bad;
                            if(!parity(delta))
                                seen|=1u<<(bool(delta&a)+2*bool(delta&b));
                        }
                        // Bits 1,2,3 mean the other three words are forbidden.
                        // Bit 0 would mean extract() already found this equation.
                        if(seen!=14u)continue;
                        bool rhs=!parity(bad);
                        if(std::none_of(eq.begin(),eq.end(),[&](const Eq &e) {
                            return e.m==mask && e.rhs==rhs;
                        })) eq.push_back({mask,rhs});
                    }
                }
                if(allowance<=0)break;
            }
            stats[ROWS]=eq.size();
        }
'''
def source(cpp,name):
    base={'bridge':'unified','bridge_single':'single','bridge_both':'combined'}
    code=original_source(cpp,base.get(name,name))
    if name in base:
        marker='        // Two forbidden opposite pairs on a support prove a signed link.'
        assert code.count(marker)==1
        code=code.replace(marker,RULE+marker)
    return code

def compile_arm(repo,name):
    save=build.source
    try:
        build.source=source
        return build.build(repo,name)
    finally:build.source=save

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument('repo')
    p.add_argument('cnf')
    p.add_argument('--variant',choices=['bridge','bridge_single','bridge_both',*VARIANTS],default='bridge_single')
    args=p.parse_args()
    obj=compile_arm(args.repo,args.variant)
    print(json.dumps(obj.solver.solve(*obj.module.read(args.cnf),trace=True),indent=2))
