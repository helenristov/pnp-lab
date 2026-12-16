// LockLab 19. Inputs are strict triples, n, a live-bit cutoff, a node budget.
// No reference answers enter this executable. Internal counts cover discovery only.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <vector>
#include <stdexcept>
#include <string>
#include <cstdint>
using namespace std;
using U=uint64_t;
using Big=__uint128_t;
using Row=array<int,3>;
struct Run {
  int n,q,mode;
  const vector<Row>& rows;
  vector<vector<pair<int,int>>> adj;
  vector<int> value,trail,cert;
  vector<U> degree,score;
  vector<Row> live;
  U visits=0,limit,reads=0,second=0,watched=0,kept=0;
  int slot(int a) const {return 2*abs(a)+(a<0);}
  int sign(int a) const {return a>0?value[a]:-value[-a];}
  Run(int n,int q,int mode,U limit,const vector<Row>& rows):n(n),q(q),mode(mode),rows(rows),
      adj(2*n+2),value(n+1),degree(2*n+2),score(2*n+2),limit(limit){
    for(auto a:rows) for(int j=0;j<3;j++)adj[slot(-a[j])].emplace_back(a[(j+1)%3],a[(j+2)%3]);
    live.reserve(rows.size());cert.reserve(8192);
  }
  bool add(int a){
    if(value[abs(a)])return sign(a)>0;
    value[abs(a)]=a>0?1:-1;
    trail.push_back(a);return true;
  }
  bool close(size_t cursor){
    while(cursor<trail.size()){
      for(auto [a,b]:adj[slot(trail[cursor++])]){
        watched++;
        int u=sign(a),v=sign(b);
        if(u>0||v>0)continue;
        if(u<0&&!add(b))return false;
        if(v<0&&!add(a))return false;
      }
    }
    return true;
  }
  int choose(){
    fill(degree.begin(),degree.end(),1);
    U mass=0;
    live.clear();
    reads+=rows.size();
    for(const auto &row:rows){
      if(sign(row[0])>0||sign(row[1])>0||sign(row[2])>0)continue;
      Row a={};int k=0;
      for(int v:row)if(!value[abs(v)])a[k++]=slot(v);
      if(k<2)throw logic_error("incomplete propagation");
      U w=k==2?8:1;
      mass+=w*k;
      for(int j=0;j<k;j++)degree[a[j]]+=w;
      if(mode>=2)live.push_back(a);
    }
    if(mode>=2){
      // Opposite occurrence weights for the partners of a literal.
      U mu=1+mass/(2*(n-trail.size()));
      bool polarized=mode>=3;
      auto weight=[&](int l)->U{return polarized?degree[l^1]:(degree[l]+degree[l^1])/2;};
      fill(score.begin(),score.end(),mu*mu);
      second+=live.size();
      for(auto a:live){
        U x=weight(a[0]),y=weight(a[1]);
        if(a[2]){
          U z=weight(a[2]);
          score[a[0]]+=y*z;score[a[1]]+=x*z;score[a[2]]+=x*y;
        }else{
          score[a[0]]+=8*mu*y;score[a[1]]+=8*mu*x;
        }
      }
      if(mode==4){
        // A third pass. Round each message relative to its mean and cap at
        // eight times the mean. 256 fixed-point units represent 1.
        auto count=2*(n-trail.size());
        U total=0;
        for(int j=1;j<=n;j++)if(!value[j])total+=score[2*j]+score[2*j+1];
        for(int j=1;j<=n;j++)if(!value[j])for(int l:{2*j,2*j+1})
          degree[l]=min<U>(2048,max<U>(1,U((Big(score[l])*count*256+total/2)/total)));
        fill(score.begin(),score.end(),256*256);
        second+=live.size();
        for(auto a:live){
          U x=weight(a[0]),y=weight(a[1]);
          if(a[2]){
            U z=weight(a[2]);
            score[a[0]]+=y*z;score[a[1]]+=x*z;score[a[2]]+=x*y;
          }else{
            score[a[0]]+=8*256*y;score[a[1]]+=8*256*x;
          }
        }
      }
    }
    const auto& source=mode>=2?score:degree;
    Big best=0; int pick=0;
    for(int j=1;j<=n;j++)if(!value[j]){
      U a=source[2*j],b=source[2*j+1];
      Big s=(mode==1||mode>=3)?Big(a)*b:Big(a)+b;
      if(s>best){pick=j;best=s;}
    }
    if(!pick)throw logic_error("missing pivot");
    return pick;
  }
  bool walk(size_t cursor){
    if(visits==limit)return false;
    visits++;
    if(!close(cursor)){cert.push_back(0);return true;}
    if(n-int(trail.size())<=q){cert.push_back(-1);kept++;return true;}
    int v=choose();cert.push_back(v);
    size_t p=trail.size();
    for(int lit:{v,-v}){
      if(!add(lit))throw logic_error("assigned pivot");
      if(!walk(p))return false;
      while(trail.size()>p){value[abs(trail.back())]=0;trail.pop_back();}
    }
    return true;
  }
};
int main(){
  ios::sync_with_stdio(false);cin.tie(nullptr);
  int n,m,q,mode,output;U lim;
  while(cin>>n>>m>>q>>mode>>lim>>output){
    if(n<3||n>1024||m<0||m>20000||q<0||q>n||mode<0||mode>4)throw runtime_error("header");
    vector<Row> rows(m);
    for(auto &a:rows){
      if(!(cin>>a[0]>>a[1]>>a[2]))throw logic_error("bad row");
      for(int i=0;i<3;i++)if(!a[i]||a[i]<-n||a[i]>n||abs(a[i])==abs(a[(i+1)%3]))throw runtime_error("not strict");
    }
    auto start=chrono::steady_clock::now();
    Run solver(n,q,mode,lim,rows);bool ok=solver.walk(0);
    auto dt=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
    cout<<ok<<" "<<solver.visits<<" "<<solver.reads<<" "<<solver.second<<" "<<solver.watched<<" "<<solver.kept<<" "<<dt;
    if(ok&&output)for(int x:solver.cert)cout<<" "<<x;
    cout<<"\n";
  }
}
