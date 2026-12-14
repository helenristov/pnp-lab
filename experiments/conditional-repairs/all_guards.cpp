// Audit all choices of fixed, unchanged guard sets on the 27-dial example.
// Compile with c++ -O3 -std=c++17. No SAT software needed.
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <unordered_set>
using namespace std;
using u = unsigned;
using Count = uint64_t;
struct Bucket {vector<u> src, dst;};
vector<u> keys;
unordered_set<u> valid;
Count visited, skipped, wins, rejected;
array<Count,27> winSize;
int fewest=28,firstTarget;
u firstGuard;
vector<pair<u,u>> firstMaps;
int t;
bool fits(const vector<Bucket>& boxes,u guard){
    vector<pair<u,u>> result;
    for(const auto &b:boxes){
        if (b.src.empty()) continue;
        bool ok=false;
        for(auto y:b.dst){
            auto flip=b.src[0]^y;
            bool all=true;
            for(auto x:b.src)if(!valid.count(x^flip)){all=false;break;}
            if(all){
                result.push_back({b.src[0]&guard,flip});
                ok=true;break;
            }
        }
        if(!ok)return false;
    }
    if(__builtin_popcount(guard)<fewest){
        fewest=__builtin_popcount(guard);
        firstGuard=guard;firstTarget=t;firstMaps=result;
    }
    return true;
}
void scan(const vector<Bucket>& boxes,u guard,int start){
    visited++;
    for(const auto &b:boxes){
        if(b.src.size()>b.dst.size()){
            // A fixed XOR maps distinct inputs to distinct outputs.
            // Every refinement still has a deficient bucket somewhere.
            int remaining=27-start-int(abs(t)>start);
            skipped+=Count(1)<<remaining;
            return;
        }
    }
    if(fits(boxes,guard)){wins++;winSize[__builtin_popcount(guard)]++;}
    else rejected++;
    for(int j=start;j<27;++j){
        if(j+1==abs(t))continue;
        u m=1u<<j;
        vector<Bucket> children;
        children.reserve(2*boxes.size());
        bool bad=false;
        for(auto &b:boxes){
            size_t n=0,k=0;
            for(auto x:b.src)n+=bool(x&m);
            for(auto x:b.dst)k+=bool(x&m);
            if(n>k||b.src.size()-n>b.dst.size()-k){bad=true;break;}
            if(n==0||n==b.src.size()){
                Bucket z;
                z.src=b.src;
                for(auto x:b.dst)if(bool(x&m)==bool(n))z.dst.push_back(x);
                children.push_back(move(z));
                continue;
            }
            Bucket a[2];
            for(auto x:b.src)a[bool(x&m)].src.push_back(x);
            for(auto y:b.dst)a[bool(y&m)].dst.push_back(y);
            children.push_back(move(a[0]));children.push_back(move(a[1]));
        }
        if(bad){skipped+=Count(1)<<(26-j-int(abs(t)>j+1));visited++;}
        else scan(children,guard|m,j+1);
    }
}
int main(){
    // Generate 16 valid even-parity grids from 4 free coordinates.
    vector<u> grids;
    for(u x=0;x<512;x++){
        bool ok=true;
        for(int j=0;j<3;j++)
            if(__builtin_parity(x&(7u<<(3*j)))||__builtin_parity(x&(73u<<j)))ok=false;
        if(ok)grids.push_back(x);
    }
    assert(grids.size()==16);
    int links[][3]={{-1,18,26},{-7,18,-23},{-6,16,-24},{-3,18,-19},{2,-16,-25},
                    {5,-13,24},{9,-10,27},{-2,11,-20},{-2,-15,-25}};
    for(auto z:grids)for(auto y:grids)for(auto x:grids){
        auto a=x+(y<<9)+(z<<18);bool ok=true;
        for(auto &c:links){
            bool hit=false;
            for(int v:c) hit|=(bool(a&(1u<<(abs(v)-1)))==(v>0));
            if(!hit){ok=false;break;}
        }
        if(ok){keys.push_back(a);valid.insert(a);}
    }
    assert(valid.size()==1221);
    for(int i=1;i<=27;++i)for(int sign:{-1,1}){
        t=sign*i;
        Bucket b;
        for(auto x:keys)(bool(x&(1u<<(i-1)))==(sign>0)?b.dst:b.src).push_back(x);
        auto last=skipped+rejected+wins;
        scan({b},0,0);
        assert(skipped+rejected+wins-last==(Count(1)<<26));
    }
    cout<<"Keys "<<valid.size()<<"\nCovered "<<skipped+rejected+wins<<"\nPruned by counts "<<skipped<<"\nFailed translation "<<rejected<<"\nSuccess "<<wins<<"\n";
    if(wins){
        cout<<"Minimum "<<fewest<<" target "<<firstTarget<<" guard mask "<<firstGuard<<"\n";
        for(auto [g,m]:firstMaps)cout<<g<<" -> "<<m<<"\n";
        for(int i=0;i<=26;++i)if(winSize[i])cout<<"Size "<<i<<" wins "<<winSize[i]<<"\n";
    }
}
