// Independent replay. No branching heuristic. A table of non-false literal
// counts implements unit propagation, separately from the producer.
// A proof line is preorder: 0 conflict, -1 solved cube, i>0 both branches,
// -2-j reuse earlier completed node j with exactly the same residual clauses.
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <array>
#include <algorithm>
#include <bitset>
#include <unordered_map>
using namespace std;
constexpr int W=256;
using Bits=bitset<W>;
using U=unsigned __int128;
#define need(x) do {if(!(x))throw runtime_error(string("Rejected at line ")+to_string(__LINE__)+": "+#x);}while(0)
U shl(U a,int q){if(!a)return 0;need(q>=0&&q<128&&(a<<q)>>q==a);return a<<q;}
string dec(U v){return v>=10?dec(v/10)+char('0'+v%10):string(1,'0'+v%10);}
struct Result {U count=0;Bits key;};
struct Cached {string signature;Result part;};
struct Replay {
  int n,m;
  vector<array<int,3>> form;
  vector<vector<int>> occur;
  vector<int> value,left,log,cert;
  vector<bool>want;
  unordered_map<int,Cached> memo;
  Bits ones,freebits,first,vars;
  array<Bits,W> pivots;
  bool found=false;
  int index=0,d=0;
  int eval(int x)const{return x>0?value[x]:-value[-x];}
  string bits(const Bits& x)const{string s;for(int i=0;i<n;i++)s+=x[i]?'1':'0';return s;}
  void add(Bits x){
    for(int j=0;j<n;j++)if(x[j]){
      if(!pivots[j][j]){pivots[j]=x;d++;return;}
      x^=pivots[j];
    }
  }
  void record(Bits x,Bits extra){
    if(!found){first=x;found=true;}
    add(first^x);
    // Every currently free variable outside the residual can change by itself.
    if(extra.any())for(int j=0;j<n;j++)if(extra[j]&&!vars[j]){
      vars[j]=true;Bits e;e[j]=true;add(e);
    }
  }
  bool propagate(int lit){
    if(!lit)return true;
    vector<int> queue(1,lit);
    bool ok=true;
    while(!queue.empty()&&ok){
      int x=queue.back();queue.pop_back();int v=abs(x);
      if(eval(x)>0)continue;
      if(eval(x)<0)return false;
      log.push_back(x);value[v]=x>0?1:-1;
      ones[v-1]=x>0;freebits[v-1]=false;
      for(int c:occur[n-x]){
        int a=--left[c];
        if(!a)ok=false;
        else if(a==1)for(int y:form[c])if(!eval(y))queue.push_back(y);
      }
    }
    return ok;
  }
  void undo(size_t p){
    while(log.size()>p){
      int x=log.back();log.pop_back();
      for(int c:occur[n-x])left[c]++;
      value[abs(x)]=0;ones[abs(x)-1]=false;freebits[abs(x)-1]=true;
    }
  }
  // Compare every residual literal in row order. Satisfied clauses disappear.
  string residual(Bits& active){
    string s;
    for(int i=0;i<m;i++){
      const auto &a=form[i];
      if(eval(a[0])>0||eval(a[1])>0||eval(a[2])>0)continue;
      int pos=0;
      for(int j=0;j<3;j++)if(!eval(a[j])){active[abs(a[j])-1]=true;pos|=(1<<j);}
      need(pos>0);for(int j=0;j<3;j++){
        int z=(pos&(1<<j))?n+1+a[j]:0;
        s.push_back(char(z&255));s.push_back(char(z>>8));
      }
    }
    return s;
  }
  Result visit(int lit){
    int at=index++;
    need(at>=0&&at<int(cert.size()));int code=cert[at];
    size_t size=log.size();Result r;
    bool ok=propagate(lit);
    if(!ok)need(code==0);
    else {
      need(code!=0);
      Bits active;string sig;
      if(code<0||want[at])sig=residual(active);
      if(code==-1){
        need(sig.empty());r.count=shl(1,freebits.count());r.key=ones;record(ones,freebits);
      }else if(code<=-2){
        auto it=memo.find(-2-code);need(it!=memo.end()&&sig==it->second.signature);
        auto &z=it->second.part;Bits extra=freebits&~active;
        r.count=shl(z.count,extra.count());
        if(r.count){r.key=ones|z.key;record(r.key,extra);}
      }else{
        need(code<=n&&!value[code]);
        auto a=visit(code),b=visit(-code);
        r.count=a.count+b.count;need(r.count>=a.count);
        if(r.count)r.key=a.count?a.key:b.key;
      }
      if(want[at]){
        int q=(freebits&~active).count();
        U count=0;
        if(r.count){need(q<128);count=r.count>>q;need(shl(count,q)==r.count);}
        memo.emplace(at,Cached{move(sig),{count,r.key&active}});
      }
    }
    undo(size);return r;
  }
  void run(){
    string p,h;need(bool(cin>>p>>h>>n>>m)&&p=="p"&&h=="cnf"&&n>=3&&n<=W&&m>0&&m<8192);
    occur.resize(2*n+1);value.assign(n+1,0);left.assign(m,3);
    for(int i=0;i<n;i++)freebits[i]=true;
    for(int i=0;i<m;i++){
      array<int,3> a;int t;need(bool(cin>>a[0]>>a[1]>>a[2]>>t)&&t==0);
      for(int j=0;j<3;j++){
        int l=a[j];need(l!=0&&l>=-n&&l<=n&&l!=a[(j+1)%3]&&l!=-a[(j+1)%3]);
        occur[n+l].push_back(i);
      }form.push_back(a);
    }
    int k;while(cin>>k){need(k>=-1000000000);cert.push_back(k);}
    need(cin.eof()&&cert.size()<=size_t(n)*n*n);
    want.assign(cert.size(),false);
    for(int v:cert)if(v<=-2){need(-2-v<int(cert.size()));want[-2-v]=true;}
    Result all=visit(0);need(index==int(cert.size())&&found==(all.count>0));
    cout<<index<<" "<<memo.size()<<" "<<dec(all.count)<<" "<<d<<"\n";
    if(found){
      cout<<bits(first)<<"\n";
      for(int j=0;j<n;j++)if(pivots[j][j])cout<<bits(pivots[j])<<"\n";
    }
  }
};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);Replay a;a.run();}
