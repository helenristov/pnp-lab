// Unlimited diagnostic search only. Never linked into the rewrite engine.
// Witness keys show which dials can vary. A final decision tree proves the rest fixed.
#define DIAGNOSTIC
#include "rewrite.cpp"
#include <string>
struct Diagnostic {
    int n;
    CNF f;
    Stats stat;
    UP up;
    vector<string> keys;
    vector<int> same,proof;
    Count nodes=0;
    Diagnostic(int n,const CNF& clauses):n(n),f(clauses),up(n,f,stat),same(n+1,1){}
    bool agreed(){
        if(keys.empty())return false;
        for(int i=1;i<=n;i++)if(same[i] && up.val[i]!=(keys.front()[i-1]=='1'?1:-1))return false;
        return true;
    }
    void record(){
        string s;
        for(int i=1;i<=n;i++){
            int b=up.val[i];
            if(!b)b=(!keys.empty() && keys.front()[i-1]=='0')?1:-1;
            s+=b>0?'1':'0';
        }
        if(!keys.empty()){
            for(int i=1;i<=n;i++)if(keys.front()[i-1]!=s[i-1])same[i]=0;
        }
        bool first=keys.empty();
        keys.push_back(s);
        if(first && up.trail.size()<size_t(n))record(); // both settings of all free bits
    }
    void walk(size_t old,bool cert){
        ++nodes;
        if(!up.propagate(old)){
            if(cert)proof.push_back(0);
            return;
        }
        if(agreed()){
            if(cert)proof.push_back(-1);
            return;
        }
        vector<int> w(n+1);
        for(auto c:f){
            bool yes=false;
            int open=0;
            for(int x:c)if(x){yes|=up.sign(x)>0;open+=!up.sign(x);}
            if(yes)continue;
            if(open<2)throw logic_error("propagation incomplete");
            for(int x:c)if(x && !up.sign(x))w[abs(x)]+=open==2?8:1;
        }
        int i=max_element(w.begin(),w.end())-w.begin();
        if(!w[i]){
            if(cert)throw logic_error("counterexample to fixed dials");
            record();
            return;
        }
        if(cert)proof.push_back(i);
        int a=i;
        if(!cert && !keys.empty() && keys.front()[i-1]=='1')a=-i;
        auto pos=up.trail.size();
        up.add(a);
        walk(pos,cert);
        up.undo(pos);
        up.add(-a);
        walk(pos,cert);
        up.undo(pos);
    }
    void run(){
        walk(0,false);up.undo(0);
        walk(0,true);
        cout<<"{\"keys\":[";
        for(size_t i=0;i<keys.size();i++){if(i)cout<<",";cout<<"\""<<keys[i]<<"\"";}
        cout<<"],\"tree\":[";
        for(size_t i=0;i<proof.size();i++){if(i)cout<<",";cout<<proof[i];}
        cout<<"],\"nodes\":"<<nodes<<"}\n";
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string p,h;int n,m;
    while(cin>>p>>h>>n>>m){
        if(p!="p" || h!="cnf" || n<1 || n>256 || m<0)throw runtime_error("header");
        CNF f;
        for(int i=0;i<m;i++){
            Clause a={};
            int term=0;
            if(!(cin>>a[0]>>a[1]>>a[2]>>term)||term)throw runtime_error("strict triples only");
            for(int x:a)if(!x||x>n||x< -n)throw runtime_error("index");
            if(abs(a[0])==abs(a[1])||abs(a[0])==abs(a[2])||abs(a[1])==abs(a[2]))throw runtime_error("repetition");
            f.push_back(a);
        }
        Diagnostic(n,f).run();
    }
}
