// Independent exact test for every target and every subset of unchanged guards.
// x and y agree on guards iff (x xor y) & guards == 0. Their difference
// in each nine-cell grid is one of the same 16 even-parity patterns.
// Equal partitions of those 16 rows give equivalent guard sets.
#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <cstdint>
#include <vector>
#include <map>
using namespace std;
using u=unsigned;
using U=uint64_t;
struct Part {
    u guard=0;
    U ways=0;
    array<int,16> classes;
};
vector<int> patterns;
vector<Part> parts(int excluded){
    map<u,Part> table;
    for(u g=0;g<512;g++){
        if(g&excluded)continue;
        u kernel=0;
        for(int p=0;p<16;p++)if(!(patterns[p]&g))kernel|=1u<<p;
        auto &r=table[kernel];
        r.ways++;
        if(r.ways>1 && __builtin_popcount(g)>=__builtin_popcount(r.guard))continue;
        r.guard=g;
        for(int i=0;i<16;i++){
            int j=0;
            while((patterns[i]^patterns[j])&g)j++;
            r.classes[i]=j;
        }
    }
    vector<Part> rows;
    for(auto &v:table)rows.push_back(v.second);
    return rows;
}
int wide[4096];
bool good[4096];
int linkrow[9][3]={{-1,18,26},{-7,18,-23},{-6,16,-24},{-3,18,-19},{2,-16,-25},{5,-13,24},{9,-10,27},{-2,11,-20},{-2,-15,-25}};
int main(){
    // Sort the grid words. Since this is a binary linear subspace, the
    // enumeration index respects XOR. Verify this before using compact IDs.
    for(int x=0;x<512;x++){
        bool ok=true;
        for(int j=0;j<3;j++)if(__builtin_parity(x&(7<<(3*j)))||__builtin_parity(x&(73<<j)))ok=false;
        if(ok)patterns.push_back(x);
    }
    assert(patterns.size()==16);
    for(int i=0;i<16;i++)for(int j=0;j<16;j++)assert((patterns[i]^patterns[j])==patterns[i^j]);
    int total=0;
    for(int x=0;x<4096;x++){
        wide[x]=patterns[x&15]|(patterns[(x>>4)&15]<<9)|(patterns[x>>8]<<18);
        good[x]=true;
        for(auto &row:linkrow){
            bool ok=false;
            for(int t:row)ok|=(bool(wide[x]&(1<<(abs(t)-1)))==(t>0));
            if(!ok){good[x]=false;break;}
        }
        total+=good[x];
    }
    assert(total==1221);
    vector<Part> sets[10];
    for(int j=0;j<10;j++)sets[j]=parts(j==9?0:1<<j);
    static int first[4096],prev[4096],done[4096],dhead[4096],dprev[4096];
    U covered=0,hits=0;int cases=0,minimum=28,example=0;u eg=0;
    for(int j=0;j<27;j++)for(int sign=0;sign<2;sign++){
        vector<int> src,dest;
        for(int x=0;x<4096;x++)if(good[x])
            (bool(wide[x]&(1<<j))==sign?dest:src).push_back(x);
        assert(!src.empty()&&!dest.empty());
        const auto &A=sets[j<9?j:9],&B=sets[(j>=9&&j<18)?j-9:9],&C=sets[j>=18?j-18:9];
        U local=0;
        auto count=0;
        for(const auto&a:A)for(const auto&b:B)for(const auto&c:C){
            U mult=a.ways*b.ways*c.ways;
            local+=mult;cases++;
            if(src.size()>dest.size())continue;
            // Equivalence classes (bins) of keys with the same guard pattern.
            auto bin=[&](int x){return a.classes[x&15]+16*b.classes[(x>>4)&15]+256*c.classes[x>>8];};
            vector<int> active;
            bool ok=true;
            for(int x:dest){
                int q=bin(x);
                if(done[q]!=cases){dhead[q]=-1;first[q]=-1;done[q]=cases;}
                dprev[x]=dhead[q];dhead[q]=x;
            }
            for(int x:src){
                int q=bin(x);
                if(done[q]!=cases){ok=false;break;}
                if(first[q]<0)active.push_back(q);
                prev[x]=first[q];first[q]=x;
            }
            if(!ok)continue;
            for(auto q:active){
                bool found=false;
                for(int y=dhead[q];y>=0;y=dprev[y]){
                    int shift=y^first[q];
                    int old=prev[first[q]];
                    while(old>=0 && good[old^shift])old=prev[old];
                    if(old<0){found=true;break;}
                }
                if(!found){ok=false;break;}
            }
            if(ok){
                hits+=mult;count++;
                u g=a.guard|(b.guard<<9)|(c.guard<<18);
                if(__builtin_popcount(g)<minimum){
                    minimum=__builtin_popcount(g);eg=g;example=(j+1)*(sign?1:-1);
                }
            }
        }
        assert(local==(U(1)<<26));covered+=local;
        if(count)cout<<"signed target "<<(j+1)*(sign?1:-1)<<" partitions with a repair "<<count<<endl;
    }
    cout<<"keys "<<total<<"\npartitions across signed targets "<<cases<<"\ncovered "<<covered<<"\nsuccessful "<<hits<<endl;
    if(hits)cout<<"minimum guard count "<<minimum<<" example "<<example<<" guard bit mask "<<eg<<endl;
}
