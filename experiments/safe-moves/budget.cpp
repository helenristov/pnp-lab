// A different, node-limited proof search. No archive label or solution is supplied.
// For research we finish the first sweep even if a key was found earlier.
#define DIAGNOSTIC
#include "rewrite.cpp"
#include <string>
struct Probe {
    int n;
    CNF f;
    Stats stat;
    UP up;
    vector<int> tree;
    string key;
    int count,limit;
    Probe(int n,const CNF& f):n(n),f(f),up(n,this->f,stat),count(0),limit(0){}
    int walk(size_t pos){
        if(count>=limit)return 0;
        ++count;
        if(!up.propagate(pos)){tree.push_back(0);return -1;}
        vector<int> w(n+1);
        for(auto c:f){
            bool yes=false;
            int open=0;
            for(int x:c){yes|=up.sign(x)>0;open+=!up.sign(x);}
            if(yes)continue;
            if(open<2)throw logic_error("bad unit closure");
            for(int x:c)if(!up.sign(x))w[abs(x)]+=open==2?8:1;
        }
        int x=max_element(w.begin(),w.end())-w.begin();
        if(!w[x]){
            for(int j=1;j<=n;j++)key+=up.val[j]>0?'1':'0';
            return 1;
        }
        tree.push_back(x);
        auto p=up.trail.size();
        up.add(x);
        int a=walk(p);
        up.undo(p);
        if(a>=0)return a;
        up.add(-x);
        int b=walk(p);
        up.undo(p);
        return b;
    }
    int call(int lit,int cap){
        tree.clear();key.clear();count=0;limit=cap;
        auto old=up.trail.size();
        if(lit)up.add(lit);
        int r=walk(old);
        up.undo(old);
        return r;
    }
    void print_tree(){
        cout<<"[";
        for(size_t j=0;j<tree.size();j++){if(j)cout<<",";cout<<tree[j];}
        cout<<"]";
    }
    void run(){
        int root=call(0,2*n*n);
        cout<<"{\"root\":"<<root<<",\"root_nodes\":"<<count<<",\"root_key\":\""<<key<<"\",\"root_tree\":";
        if(root==-1)print_tree();else cout<<"[]";
        cout<<",\"rounds\":[";
        for(int round=0;round<=n;round++){
            if(round)cout<<",";
            cout<<"{\"proofs\":[";
            int result=0; Count used=0,first=0;
            vector<int> fixed;
            string sat;
            for(int x=1;x<=n;x++)if(!up.val[x]){
                int fail=0;
                for(int a:{x,-x}){
                    int r=call(a,n);
                    used+=count;
                    if(r==1 && sat.empty()){sat=key;first=used;}
                    if(r==-1){
                        if(!fixed.empty())cout<<",";
                        cout<<"["<<a<<",";
                        print_tree();cout<<"]";
                        fixed.push_back(-a);++fail;
                    }
                }
                if(fail==2){result=-1;first=used;break;}
            }
            if(!sat.empty()){
                if(result<0)throw logic_error("inconsistent");
                result=1;
            }
            if(!result && !fixed.empty()){
                auto p=up.trail.size();
                bool ok=true;
                for(int x:fixed)if(!up.add(x))ok=false;
                if(!ok|| !up.propagate(p))result=-1;
                else if(up.trail.size()==size_t(n)){
                    for(int j=1;j<=n;j++)sat+=up.val[j]>0?'1':'0';
                    result=1;
                }
            }
            cout<<"],\"key\":\""<<sat<<"\",\"result\":"<<result<<",\"nodes\":"<<used<<",\"first\":"<<first<<"}";
            if(result || fixed.empty())break;
        }
        cout<<"]}\n";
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
        Probe(n,f).run();
    }
}
