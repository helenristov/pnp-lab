// C++17. Follow-up exact rank threshold test for <= 63 named variables.
// Input: variable count, number of triples, cap, GF(2) row masks, then triples.
// Output: visited states, count (or -1 if impossible), chosen variable numbers.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

using Mask=std::uint64_t;
using State=std::array<Mask,64>;
using Edge=std::array<int,3>;
struct Test {
    int n, cap;
    unsigned long long nodes=0;
    std::vector<int> path;
    std::vector<Edge> triples;
    int frequency[64]={};
    bool visit(const State& value) {
        ++nodes;
        // Look for an uncovered triple. Values are forms modulo the current span.
        Edge first={};
        for (auto e:triples) {
            if(value[e[0]] && value[e[1]] && value[e[2]]) {first=e;break;}
        }
        if(!first[0]) return true;
        if(int(path.size())>=cap) return false;
        // Branch on a variable that the final span must contain.
        for(int j=0;j<3;++j){
            int i=first[j];
            auto v=value[i];
            bool dup=false;
            for(int l=0;l<j;++l) if(value[first[l]]==v) dup=true;
            if(dup) continue;
            auto bit=v&(-v);
            State w=value;
            for(int t=1;t<=n;++t) if(w[t]&bit) w[t]^=v;
            path.push_back(i);
            if(visit(w))return true;
            path.pop_back();
        }
        return false;
    }
    bool decide(State forms){
        for(auto &e:triples) for(int i:e) ++frequency[i];
        for(auto &e:triples) std::sort(e.begin(),e.end(),[&](int x,int y){
            return frequency[x]!=frequency[y]?frequency[x]>frequency[y]:x<y;
        });
        auto weight=[&](const Edge &e){return frequency[e[0]]+frequency[e[1]]+frequency[e[2]];};
        std::sort(triples.begin(),triples.end(),[&](const Edge &a,const Edge &b){
            return weight(a)!=weight(b)?weight(a)>weight(b):a<b;
        });
        return visit(forms);
    }
};
int main(){
    int n,m,cap;
    while(std::cin>>n>>m>>cap){
        if(n<1||n>63||m<0||cap<0)return 1;
        Test t;
        t.n=n;t.cap=cap;
        State forms={};
        for(int i=1;i<=n;++i) if(!(std::cin>>forms[i]))return 1;
        for(int i=0;i<m;++i){
            Edge e;
            for (int &z:e) if(!(std::cin>>z)||z<1||z>n)return 1;
            t.triples.push_back(e);
        }
        bool ok=t.decide(forms);
        std::cout<<t.nodes<<" "<<(ok?int(t.path.size()):-1);
        for(int z:t.path)std::cout<<" "<<z;
        std::cout<<std::endl;
    }
}
