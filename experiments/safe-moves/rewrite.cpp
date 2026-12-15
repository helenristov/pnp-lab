// LockLab Note 17. No solution, graph annotation or prior verdict enters this program.
// Input stream of normalized DIMACS formulas with no comments. One JSON line per result.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <utility>
using namespace std;
using Clause=array<int,3>; // zeros trail, signed 1-based literals
using CNF=vector<Clause>;
using Count=long long;
int code(int l){ return 2*abs(l)+(l<0); }
int sizeOf(Clause a){return (a[0]!=0)+(a[1]!=0)+(a[2]!=0);}
bool image(Clause& a,int x,int y,int top) {
    Clause r={};
    int k=0;
    for(int u:a) {
        if(!u)break;
        if(abs(u)==x) u=(u>0?y:-y);
        if(u==top)return false;
        if(u==-top)continue;
        if(r[0]==u || r[1]==u)continue;
        if(r[0]==-u || r[1]==-u)return false;
        r[k++]=u;
    }
    if(k==3 && r[1]>r[2])swap(r[1],r[2]);
    if(k>1 && r[0]>r[1])swap(r[0],r[1]);
    if(k==3 && r[1]>r[2])swap(r[1],r[2]);
    a=r;
    return true;
}
void normalize(CNF& f) {
    sort(f.begin(),f.end());
    f.erase(unique(f.begin(),f.end()),f.end());
}

struct Stats { Count probes=0,moves=0,queries=0,pivots=0,removed=0; };
struct UP {
    int n;
    vector<vector<pair<int,int>>> occur;
    vector<int> trail;
    vector<signed char> val;
    vector<int> live,units;
    Stats& stat;
    bool empty=false;
    UP(int n,const CNF& f,Stats& s):n(n),occur(2*n+4),val(n+2),stat(s) {
        for(auto a:f){
            if(!a[0])empty=true;
            else if(!a[1])units.push_back(a[0]);
            for(int i=0;i<3 && a[i];i++)
                occur[code(-a[i])].push_back({a[(i+1)%3],a[(i+2)%3]});
        }
        for(int i=1;i<=n;i++)if(!occur[code(i)].empty() || !occur[code(-i)].empty())live.push_back(i);
    }
    int sign(int x)const{return x>=0?val[x]:-val[-x];}
    bool add(int x){
        if(!x)return false;
        if(val[abs(x)])return sign(x)>0;
        val[abs(x)]=x>0?1:-1;
        trail.push_back(x);
        return true;
    }
    void undo(size_t p){while(trail.size()>p){val[abs(trail.back())]=0;trail.pop_back();}}
    bool propagate(size_t p){
        ++stat.probes;
        for(;p<trail.size();p++){
            for(auto [a,b]:occur[code(trail[p])]){
                int sa=sign(a),sb=sign(b);
                if(sa>0 || sb>0) continue;
                if(!a || sa<0){if(!add(b))return false;}
                else if(!b || sb<0){if(!add(a))return false;}
            }
        }
        return true;
    }
    // Both values of one new pivot must lead to a contradiction.
    vector<int>* proof=nullptr;
    void leaf(){if(proof)proof->push_back(0);}
    bool branch(size_t p,int depth){
        if(!propagate(p)){leaf();return true;}
        return split(depth);
    }
    bool split(int depth){
        if(!depth)return false;
        auto p=trail.size();
        for(int i:live)if(!val[i]){
            ++stat.pivots;
            auto len=proof?proof->size():0;
            if(proof)proof->push_back(i);
            add(i);
            bool a=branch(p,depth-1);
            undo(p);
            if(!a){if(proof)proof->resize(len);continue;}
            add(-i);
            bool b=branch(p,depth-1);
            undo(p);
            if(b)return true;
            if(proof)proof->resize(len);
        }
        return false;
    }
    bool implied(Clause a,int depth){
        ++stat.queries;
        auto p=trail.size();
        bool ok=true;
        for(int u:a)if(u && !add(-u)){ok=false;break;}
        if(!ok)leaf();
        bool yes=!ok || branch(p,depth);
        undo(p);
        return yes;
    }
};

void solve(int n,CNF f,int level){
    const int top=n+1;
    Stats stat;
    normalize(f);
    vector<array<int,5>> log;
    vector<vector<int>> proofs;
    const char* ans="OPEN";
    int left=0;
    for(;;){
        UP u(n,f,stat);
        left=int(u.live.size());
        if(f.empty()){ans="SAT";break;}
        bool ok=!u.empty;
        for(int x:u.units) if(!u.add(x))ok=false;
        if(!ok || !u.propagate(0)){ans="UNSAT";break;}
        int x=0,y=0,depth=0;
        if(!u.trail.empty()){
            x=abs(u.trail.front()); y=u.trail.front()>0?top:-top;
        }else{
            vector<vector<int>> rows(n+1);
            for(int j=0;j<(int)f.size();j++)
                for(int a:f[j])if(a)rows[abs(a)].push_back(j);
            auto order=u.live;
            stable_sort(order.begin(),order.end(),[&](int i,int j){return rows[i].size()<rows[j].size();});
            auto attempt=[&](int i,int t,int d){
                ++stat.moves;
                for(int j:rows[i]){
                    Clause b=f[j];
                    if(image(b,i,t,top) && !u.implied(b,d))return false;
                }
                x=i; y=t; depth=d;
                return true;
            };
            auto constants=[&](int d){
                for(int i:order)if(attempt(i,top,d) || attempt(i,-top,d))return true;
                return false;
            };
            auto literals=[&](int d){
                for(int i:order)for(int j:u.live)if(i!=j)
                    if(attempt(i,j,d) || attempt(i,-j,d))return true;
                return false;
            };
            if(!constants(0) && !(level>=1 && literals(0)) &&
               !(level>=2 && constants(1)) && !(level>=3 && literals(1)) &&
               !(level>=4 && constants(2)))break;
        }
        log.push_back({x,y,depth,left,(int)f.size()});
        proofs.emplace_back();
        if(depth>0){
            Stats saved=stat;
            u.proof=&proofs.back();
            for(auto a:f){
                if(a[0]!=x && a[0]!=-x && a[1]!=x && a[1]!=-x && a[2]!=x && a[2]!=-x)continue;
                if(image(a,x,y,top) && !u.implied(a,depth))throw logic_error("recheck");
            }
            stat=saved;
        }
        CNF g;
        for(auto a:f)if(image(a,x,y,top))g.push_back(a);else ++stat.removed;
        normalize(g); f.swap(g);
    }
    cout<<"{\"status\":\""<<ans<<"\",\"left\":"<<left<<",\"clauses\":"<<f.size()
        <<",\"attempts\":"<<stat.moves<<",\"checks\":"<<stat.queries<<",\"propagations\":"<<stat.probes
        <<",\"pivots\":"<<stat.pivots<<",\"discarded\":"<<stat.removed<<",\"steps\":[";
    for(size_t i=0;i<log.size();i++){
        if(i)cout<<",";
        auto a=log[i];
        cout<<"["<<a[0]<<","<<a[1]<<","<<a[2]<<","<<a[3]<<","<<a[4]<<",[";
        for(size_t j=0;j<proofs[i].size();j++){if(j) cout<<",";cout<<proofs[i][j];}
        cout<<"]]";
    }
    cout<<"]}\n";
}

#ifndef DIAGNOSTIC
int main(int argc,char** argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(argc!=2)throw runtime_error("specify stage 0..4");
    int level=stoi(argv[1]);if(level<0||level>4)throw runtime_error("stage");
    string p,h;
    int n,m;
    while(cin>>p>>h>>n>>m){
        if(p!="p"||h!="cnf"||n<1||m<0||n>1000000) throw runtime_error("header");
        CNF f;
        for(int j=0;j<m;j++){
            int a=0,k=0;
            Clause c={};
            while(true){
                if(!(cin>>a))throw runtime_error("missing terminator");
                if(!a)break;
                if(a>n||a< -n||k==3)throw runtime_error("invalid width or index");
                for(int i=0;i<k;i++)if(abs(c[i])==abs(a))throw runtime_error("repeated variable");
                c[k++]=a;
            }
            if(k==3 && c[1]>c[2])swap(c[1],c[2]);
            if(k>1 && c[0]>c[1])swap(c[0],c[1]);
            if(k==3 && c[1]>c[2])swap(c[1],c[2]);
            f.push_back(c);
        }
        solve(n,f,level);
    }
}

#endif
