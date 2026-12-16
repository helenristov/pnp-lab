// Independent checker for Note 19. Uses nonfalse-position counting rather than
// the producer's lists of partner pairs. Emit all disjoint partial cubes.
#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <stdexcept>
using namespace std;
#define check(a) do { if(!(a))throw runtime_error(string("Rejected at ")+to_string(__LINE__));}while(0)
struct Check {
  int n,m,q,index=0;
  vector<array<int,3>> f;
  vector<vector<int>>occ;
  vector<int>left,x,history,tr;
  int at(int v)const{return (v<0?-1:1)*x[abs(v)];}
  bool unit(int w){
    if(!w)return true;
    vector<int>todo={w};bool ok=true;
    while(!todo.empty()&&ok){
      int z=todo.back();todo.pop_back();
      if(at(z)<0)return false;
      if(at(z)>0)continue;
      x[abs(z)]=(z>0?1:-1);history.push_back(z);
      for(int j:occ[n-z]){
        --left[j];
        if(left[j]==0)ok=false;
        else if(left[j]==1)for(int y:f[j])if(!at(y))todo.push_back(y);
      }
    }
    return ok;
  }
  void visit(int w){
    check(index<int(tr.size()));
    int v=tr[index++];size_t p=history.size();
    if(!unit(w)){check(v==0);}
    else if(v==-1){
      check(n-int(history.size())<=q);
      for(int j=1;j<=n;j++)cout<<(x[j]==0?'*':(x[j]>0?'1':'0'));
      cout<<' ';
    }else{
      check(v>=1&&v<=n&&x[v]==0&&n-int(history.size())>q);
      visit(v);visit(-v);
    }
    while(history.size()>p){
      int z=history.back();history.pop_back();x[abs(z)]=0;
      for(int j:occ[n-z])left[j]++;
    }
  }
  void run(){
    int count;check(bool(cin>>n>>m>>q>>count));
    check(n>=3&&n<=1024&&q>=0&&q<=n&&m>=0&&m<=20000&&count>0&&count<=100000000);
    x.resize(n+1);occ.resize(2*n+1);left.assign(m,3);f.resize(m);
    for(int i=0;i<m;i++){
      for(int &a:f[i]){
        check(bool(cin>>a)&&a!=0&&a>=-n&&a<=n);
        occ[n+a].push_back(i);
      }
      for(int j=0;j<3;j++)check(abs(f[i][j])!=abs(f[i][(j+1)%3]));
    }
    tr.resize(count);for(int &v:tr)check(bool(cin>>v));
    visit(0);check(index==count);cout<<"\n";
  }
};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int num;if(!(cin>>num))return 1;
  try{for(int j=0;j<num;j++){Check a;a.run();}string extra;check(!(cin>>extra));}
  catch(exception &e){cerr<<e.what()<<"\n";return 2;}
}
