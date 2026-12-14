// Optional C++17 implementation of one sweep in links.py. Input is normalized,
// zero-terminated clauses from the Python driver. Literal negation is xor 1.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using Clause = pair<int,int>;
using Binary = vector<Clause>;

int lit(int x) { return 2*(abs(x)-1)+(x<0); }
int dimacs(int x) { return (x/2+1)*(x%2?-1:1); }

struct ShortTest {
    vector<int> head, nextArc, dest, seen, active, order, stack;
    vector<pair<int,int>> work;
    explicit ShortTest(int n) : head(n,-1), seen(n,-1) {}
    void put(int v,int w) {
        if(head[v]==-1) active.push_back(v);
        nextArc.push_back(head[v]);
        head[v]=int(dest.size());
        dest.push_back(w);
    }
    void append(const Binary& clauses) {
        for(auto [p,q]: clauses) { put(p^1,q); put(q^1,p); }
    }
    bool bad(const Binary& fixed,const vector<Binary>& when,int a,int b=-1) {
        dest.clear(); nextArc.clear(); active.clear(); order.clear();
        append(fixed);
        put(a^1,a); append(when[a]);
        if(b!=-1) {put(b^1,b);append(when[b]);}
        for(int x:active) {seen[x]=seen[x^1]=-1;}
        for(int x:active) for(int root:{x,x^1}) {
            if(seen[root]!=-1) continue;
            seen[root]=0;
            work.emplace_back(root,head[root]);
            while(!work.empty()) {
                auto [v,i]=work.back();
                if(i==-1) {
                    order.push_back(v);work.pop_back();
                } else {
                    work.back().second=nextArc[i];
                    int w=dest[i];
                    if(seen[w]==-1) {
                        seen[w]=0;
                        work.emplace_back(w,head[w]);
                    }
                }
            }
        }
        int cc=0;bool bad=false;
        for(auto iter=order.rbegin();iter!=order.rend();++iter) {
            if(seen[*iter])continue;
            seen[*iter]=++cc;
            stack.push_back(*iter);
            while(!stack.empty()) {
                int v=stack.back();stack.pop_back();
                if(seen[v^1]==cc)bad=true;
                for(int j=head[v^1];j!=-1;j=nextArc[j]) {
                    int w=dest[j]^1;
                    if(seen[w]==0) {
                        seen[w]=cc;stack.push_back(w);
                    }
                }
            }
        }
        for(int v:active)head[v]=-1;
        return bad;
    }
};
int main(int argc,char**argv) {
    ios::sync_with_stdio(false);cin.tie(nullptr);
    bool prune=argc>1 && string(argv[1])=="near";
    int n=0,t;vector<int> row;vector<array<int,3>> triples;Binary fixed;
    while(cin>>t) {
        if(t) {
            n=max(n,abs(t));row.push_back(lit(t));continue;
        }
        if(row.empty() || row.size()>3)return 2;
        if(row.size()==3) triples.push_back({row[0],row[1],row[2]});
        else fixed.emplace_back(row.front(),row.back());
        row.clear();
    }
    if(!row.empty())return 2;
    vector<Binary> when(2*n);
    vector<vector<int>> adj(n);
    vector<char> used(n),failed(2*n);
    for(auto c:triples)for(int i=0;i<3;i++) {
        int a=c[i],b=c[(i+1)%3],d=c[(i+2)%3];
        used[a/2]=true;
        when[a^1].emplace_back(b,d);
        adj[a/2].push_back(b/2); adj[a/2].push_back(d/2);
    }
    for(auto [x,y]:fixed)used[x/2]=used[y/2]=true;
    set<Clause> prior(fixed.begin(),fixed.end());
    vector<int> variables;
    vector<int> marker(n,-1);
    ShortTest trial(2*n);
    uint64_t tests=0;
    Binary out;
    for(int x=0;x<n;x++)if(used[x]) {
        variables.push_back(x);
        for(int a:{2*x,2*x+1}) {
            ++tests;
            if(trial.bad(fixed,when,a)) {
                failed[a]=true;
                if(!prior.count({a^1,a^1}))out.emplace_back(a^1,-1);
            }
        }
    }
    for(int x:variables) {
        if(prune && fixed.empty())for(int y:adj[x]) {
            marker[y]=x;
            for(int z:adj[y])marker[z]=x;
        }
        for(int y:variables) {
            if(y<=x || (prune && fixed.empty() && marker[y]!=x))continue;
            for(int a:{2*x,2*x+1})for(int b:{2*y,2*y+1}) {
                if(failed[a] || failed[b])continue;
                ++tests;
                if(trial.bad(fixed,when,a,b) && !prior.count({a^1,b^1}))
                    out.emplace_back(a^1,b^1);
            }
        }
    }
    cout<<tests<<'\n';
    for(auto [a,b]:out) {
        cout<<dimacs(a);
        if(b>=0)cout<<" "<<dimacs(b);
        cout<<"\n";
    }
}
