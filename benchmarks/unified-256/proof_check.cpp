// Independent verifier for decision trees over pure 3-CNF. No calls
// to LockLab or a SAT library. Input is n m, then m triples and a newline,
// then the raw proof bytes. A nonzero byte branches 0 then 1. Zero is a
// conflict leaf. Both children must check and every byte must be consumed.
#include <array>
#include <cstdlib>
#include <iostream>
#include <vector>

using Row=std::array<int,3>;
struct Verifier {
    int n{};
    std::vector<Row> occurs[512];
    signed char value[256]{}; // -1 false, zero unknown, 1 true
    int trail[256]{}, used=0;
    long long branches=0,leaves=0;
    int maximum=0;
    static int index(int lit) {return 2*std::abs(lit)+(lit<0);}
    int truth(int lit) const {return lit>0?value[lit]:-value[-lit];}
    void push(int lit) {
        value[std::abs(lit)]=lit>0?1:-1;
        trail[used++]=lit;
    }
    // The parent is at a propagation fixed point. Only clauses whose
    // literal just became false can introduce new forced values.
    bool conflict(int lit) {
        int next=used;
        push(lit);
        while(next<used) {
            int x=trail[next++];
            for(const auto& row:occurs[index(-x)]) {
                bool ok=false;
                int count=0,last=0;
                for(int y:row) {
                    int t=truth(y);
                    if(t>0) {ok=true; break;}
                    if(t==0) {count++; last=y;}
                }
                if(ok) continue;
                if(count==0) return true;
                if(count==1) push(last);
            }
        }
        return false;
    }
    bool tree(bool dead,int depth=0) {
        int x=std::cin.get();
        if(x<0 || x>n) return false;
        if(depth>maximum) maximum=depth;
        if(x==0) {leaves++; return dead;}
        if(dead || value[x]!=0) return false;
        branches++;
        for(int choice:{-x,x}) {
            int base=used;
            if(!tree(conflict(choice),depth+1)) return false;
            while(used>base) value[std::abs(trail[--used])]=0;
        }
        return true;
    }
};
int main() {
    Verifier v;
    int m;
    if(!(std::cin>>v.n>>m) || v.n<3 || v.n>255 || m<1 || m>100000) return 1;
    for(int i=0;i<m;++i) {
        Row r;
        for(int& lit:r) if(!(std::cin>>lit) || lit==0 || lit < -v.n || lit > v.n) return 2;
        for(int a=0;a<3;++a) for(int b=a+1;b<3;++b)
            if(std::abs(r[a])==std::abs(r[b])) return 2;
        for(int lit:r) v.occurs[v.index(lit)].push_back(r);
    }
    if(std::cin.get()!='\n' || !v.tree(false) || std::cin.get()!=EOF) return 3;
    std::cout<<v.branches<<" "<<v.leaves<<" "<<v.maximum<<"\n";
}
