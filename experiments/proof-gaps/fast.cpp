// Optional C++17 implementation of P2 plus the residual occurrence pivot.
// Called only for normalized instances with at most 64 variables.
#include <array>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cstdlib>
namespace {
using Mask = std::uint64_t;
struct State {
    Mask p=0, q=0;
    bool has(int t) const {
        return (t>0 ? p : q) & (Mask(1) << (std::abs(t)-1));
    }
};
struct Tail { int a,b; };
struct Kernel {
    std::array<std::vector<Tail>,129> when;
    std::vector<std::vector<int>> f;
    bool active[65]={};
    bool up(State& s, int t) const {
        if (s.has(-t)) return false;
        if (s.has(t)) return true;
        int queue[64], end=0;
        auto push = [&](int x){
            if(s.has(-x)) return false;
            if(!s.has(x)){
                (x>0 ? s.p : s.q) |= Mask(1) << (std::abs(x)-1);
                queue[end++]=x;
            }
            return true;
        };
        if(!push(t)) return false;
        for(int j=0; j<end; ++j){
            for(auto r:when[64+queue[j]]){
                if (r.a==r.b || s.has(-r.a)){
                    if (!push(r.b)) return false;
                } else if(s.has(-r.b) && !push(r.a)) return false;
            }
        }
        return true;
    }
    bool close(State &s, const int* assumptions, int count) const {
        for(const auto& c:f){
            if(c.empty()) return false;
            if(c.size()==1 && !up(s,c[0])) return false;
        }
        for(int j=0;j<count;j++) if(!up(s,assumptions[j])) return false;
        for(int i=1;i<=64;){
            if(!active[i] || s.has(i) || s.has(-i)){ ++i; continue; }
            State left=s, right=s;
            if(!up(left,-i)){
                if(!up(s,i)) return false;
                i=1;
            } else if(!up(right,i)){
                s=left; i=1;
            } else ++i;
        }
        return true;
    }
    int pivot(State s) const{
        int frequency[65]={};
        for(const auto& c:f){
            if(std::any_of(c.begin(),c.end(),[&](int x){return s.has(x);} )) continue;
            for(int t:c) if(!s.has(-t)) frequency[std::abs(t)]++;
        }
        return int(std::max_element(frequency,frequency+65)-frequency);
    }
};
}
extern "C" void* build(const int *flat, int count){
    Kernel *k = new Kernel;
    std::vector<int> clause;
    for(int j=0;j<count;++j){
        int t=flat[j];
        if(t) { clause.push_back(t); k->active[std::abs(t)]=true; continue; }
        k->f.push_back(clause);
        int m=int(clause.size());
        if (m>=2) for(int i=0;i<m;++i){
            k->when[64-clause[i]].push_back({clause[(i+1)%m],clause[(i+m-1)%m]});
        }
        clause.clear();
    }
    return k;
}
extern "C" void release(void *k){ delete static_cast<Kernel*>(k); }
extern "C" int probe(void *k, const int *lits, int count, std::uint64_t *masks){
    State s;
    Kernel *e=static_cast<Kernel*>(k);
    if(!e->close(s,lits,count)) return -1;
    masks[0]=s.p; masks[1]=s.q;
    return e->pivot(s);
}
