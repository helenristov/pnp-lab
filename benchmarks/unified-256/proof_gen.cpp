// Untimed decision-tree certificates for the ternary SATLIB inputs.
// Reuse ranking and clause propagation. No repairs, extraction, extra
// equations, learned clauses or failed-literal shortcuts in this run.
#include "locklab.cpp"
#include <iostream>
#include <stdexcept>
namespace {
void expand(Engine& e, State s, std::vector<unsigned char>& out) {
    auto r=e.rank(s,true,true);
    if(!r.count) throw std::runtime_error("Satisfiable leaf, certificate rejected");
    int i=r.order[0];
    out.push_back(i+1);
    B v=bit(i);
    for(B value:{B(0),v}) {
        State child=s;
        if(!e.extend(child,v,value)) out.push_back(0);
        else expand(e,child,out);
    }
}
}
int main() {
    int n,m;
    if(!(std::cin>>n>>m) || n<3 || n>255 || m<1 || m>100000) return 1;
    Engine e{}; e.mode=COMBINED;
    for(int j=0;j<m;j++) {
        Clause c{};
        for(int k=0;k<3;k++) {
            int lit; if(!(std::cin>>lit) || !lit || lit < -n || lit>n) return 2;
            B v=bit(std::abs(lit)-1);
            if(c.m&v) return 2;
            c.m|=v;
            if(lit<0) c.bad|=v;
        }
        e.add(c);
    }
    std::vector<unsigned char> proof;
    try {expand(e,State{},proof);}
    catch(const std::exception& err){std::cerr<<err.what()<<"\n"; return 3;}
    std::cout.write(reinterpret_cast<const char*>(proof.data()),proof.size());
    return std::cout.good()?0:4;
}
