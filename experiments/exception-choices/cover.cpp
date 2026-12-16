// Note 18. Produce disjoint cubes and a preorder branching certificate.
// Input is a strict 3-CNF in DIMACS, with no comments. No labels or seeds.
// Use an incidence list for unit propagation. This is a diagnostic search.
#include <iostream>
#include <map>
#include <vector>
#include <array>
#include <algorithm>
#include <stdexcept>
#include <string>
using namespace std;
using Triple = array<int,3>;
struct Cover {
  int n;
  vector<Triple> rows;
  vector<vector<pair<int,int>>> pairs;
  vector<int> val,trail,score;
  vector<int> cert;
  long long limit;
  // Each entry identifies an earlier node with the same active clauses.
  map<vector<Triple>,int> memo;
  int id(int x)const{return 2*abs(x)+(x<0);}
  int sign(int x)const{return x>0?val[x]:-val[-x];}
  bool setlit(int l){
    if(val[abs(l)])return sign(l)>0;
    val[abs(l)]=l>0?1:-1;trail.push_back(l);return true;
  }
  bool close(size_t p){
    while(p<trail.size()){
      for(auto [a,b]:pairs[id(-trail[p++])]){
        int u=sign(a),v=sign(b);
        if(u>0 || v>0)continue;
        if(u<0 && !setlit(b))return false;
        if(v<0 && !setlit(a))return false;
      }
    }
    return true;
  }
  bool walk(size_t p){
    if((long long)cert.size()>=limit)return false;
    if(!close(p)){cert.push_back(0);return true;}
    fill(score.begin(),score.end(),0);
    int alive=0;
    for(const auto &a:rows){
      int x=sign(a[0]),y=sign(a[1]),z=sign(a[2]);
      if(x>0||y>0||z>0)continue;
      ++alive;
      int w=(x||y||z)?8:1;
      for(int l:a)if(!val[abs(l)])score[abs(l)]+=w;
    }
    int i=max_element(score.begin(),score.end())-score.begin();
    if(!i){cert.push_back(-1);return true;}
    if(alive<=80){
      vector<Triple> key;
      key.reserve(alive);
      for(auto c:rows)if(sign(c[0])<=0 && sign(c[1])<=0 && sign(c[2])<=0){
        for(auto &x:c)if(val[abs(x)])x=0;
        key.push_back(c);
      }
      auto added=memo.emplace(move(key),int(cert.size()));
      if(!added.second){cert.push_back(-2-added.first->second);return true;}
    }
    cert.push_back(i);
    auto mark=trail.size();
    for(int bit:{i,-i}){
      if(!setlit(bit))throw logic_error("pivot");
      if(!walk(mark))return false;
      while(trail.size()>mark){val[abs(trail.back())]=0;trail.pop_back();}
    }
    return true;
  }
  void run(){
    string p,h; int m;
    if(!(cin>>p>>h>>n>>m)||p!="p"||h!="cnf"||n<3||n>4096||m<0||m>1000000)throw runtime_error("bad header");
    val.assign(n+1,0);score.resize(n+1);pairs.resize(2*n+2);
    while(m--){
      Triple a;int t;
      if(!(cin>>a[0]>>a[1]>>a[2]>>t)||t)throw runtime_error("bad row");
      for(int j=0;j<3;j++){
        int l=a[j],u=a[(j+1)%3],v=a[(j+2)%3];
        if(!l||l>n||l< -n||l==u||l== -u)throw runtime_error("bad variable");
        pairs[id(l)].emplace_back(u,v);
      }
      rows.push_back(a);
    }
    // An incomplete traversal is never reported as a complete census.
    limit=1LL*n*n*n;
    if(!walk(0)){cout<<"OPEN\n";return;}
    for(auto v:cert)cout<<v<<' ';
    cout<<'\n';
  }
};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);Cover c;c.run();}
