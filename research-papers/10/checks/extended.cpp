#include <bits/stdc++.h>
using namespace std;
using Mask=bitset<4096>;
struct Face {int s,b;Mask pts;};
vector<Face> faces;
unordered_set<Mask> pre[13],full;
int n,lo,hi,cap;
int sizeOf(Mask a){return a.count()>>(12-n);}
bool shape(vector<Face> const& fs){
 int common=(1<<n)-1,sign=0,seen=0;
 for(auto &f:fs){
  if((sign^f.b)&seen&f.s)return false;
  sign|=f.b;seen|=f.s;common&=f.s;
 }
 if(__builtin_popcount(common)!=1||int(fs.size())!=n-3)return false;
 int deg[12]={};
 for(auto &f:fs)for(int i=0;i<n;i++)if((f.s^common)>>i&1)deg[i]++;
 multiset<int> hubs;
 for(int i=0;i<n;i++)if(deg[i]>1)hubs.insert(deg[i]);
 if(hubs!=multiset<int>{2,n-5})return false;
 for(auto &f:fs){
  int leaves=0;
  for(int i=0;i<n;i++)if((f.s>>i&1)&&deg[i]==1)leaves++;
  if(leaves!=1)return false;
 }
 return true;
}
// At n=8 the exceptional graph has one degree-two vertex and six
// vertices of degree one after removing the common literal.
bool exceptional(const vector<Face>& fs) {
 if(n!=8 || fs.size()!=4)return false;
 int g=255,seen=0,sign=0;
 for(auto f:fs){
  if((sign^f.b)&seen&f.s)return false;
  sign|=f.b;seen|=f.s;g&=f.s;
 }
 if(seen!=255 || __builtin_popcount(g)!=1)return false;
 multiset<int> degrees;
 for(int i=0;i<8;i++)if(!(g>>i&1)){
  int d=0;for(auto &f:fs)d+=(f.s>>i)&1;
  degrees.insert(d);
 }
 return degrees==multiset<int>{1,1,1,1,1,1,2};
}
int main(int argc,char**argv){
 n=stoi(argv[1]);assert(n>=8&&n<=12);
 int t=1<<(n-5);lo=21*t+5;hi=22*t;cap=(1<<n)-lo;
 for(int s=0;s<1<<n;s++)if(__builtin_popcount(s)==3)
 for(int b=s;;b=(b-1)&s){
  Mask f;for(int i=0;i<4096;i++)if((i&s)==b)f.set(i);
  faces.push_back({s,b,f});if(s==7&&b==0)pre[3].insert(f);if(!b)break;
 }
 // All masks lifted to 12 variables, so excess over the budget is permanent.
 for(int d=3;d<n;d++){
  cerr<<"prefix "<<d<<" "<<pre[d].size()<<endl;
  for(int k=1;k<=2&&d+k<=n;k++)for(auto &f:faces)
   if((f.s>>d)==(1<<k)-1 && !(f.b>>d))
    for(auto &a:pre[d]){auto u=a|f.pts;if(sizeOf(u)<=cap)pre[d+k].insert(u);}
 }
 vector<Mask> q;
 for(auto &a:pre[n]){q.push_back(a);full.insert(a);}
 cerr<<"covering prefixes "<<q.size()<<endl;
 map<int,long> hist;long other=0;
 for(size_t i=0;i<q.size();i++){
  auto a=q[i];int m=(1<<n)-sizeOf(a);
  hist[m]++;vector<Face> fs;
  for(auto &f:faces){
   auto u=a|f.pts;
   if(u==a){if(m==lo)fs.push_back(f);continue;}
   if(m>lo&&sizeOf(u)<=cap&&full.insert(u).second)q.push_back(u);
  }
  if(m==lo&&!shape(fs)){assert(exceptional(fs));other++;}
 }
 assert(hist[lo]>0 && hist[hi]>0);
 for(int j=lo+1;j<hi;j++)assert(hist[j]==0);
 assert(other==(n==8?36:0));
 // Compare against the independent count of normalized two-star shapes.
 assert(hist[lo]-other==12*((n-4)+(n-4)*(n-5)/2));
 cout<<"n "<<n<<" total normalized connected unions "<<q.size()<<"\n";
 for(int j=lo;j<=hi;j++)cout<<j<<" "<<hist[j]<<"\n";
 cout<<"other lower endpoint shapes "<<other<<endl;
}
