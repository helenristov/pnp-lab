// Separately exclude every permitted first move for the 128-dial example.
// Entire clause scans, no incremental queues or code shared with rewrite.cpp.
#include <iostream>
#include <vector>
#include <algorithm>
#include <stdexcept>
using namespace std;
using Word=__uint128_t;
struct Row{Word p,q;};
Word bit(int x){return Word(1)<<(abs(x)-1);}
vector<Row> db;
long long visits=0;
bool close(Word& t,Word& f){
    if(t&f)return false;
    for(;;){
        Word was=t|f;
        for(auto r:db){
            if((t&r.p)||(f&r.q))continue;
            Word a=(r.p|r.q)&~(t|f);
            if(!a)return false;
            if(!(a&(a-1))){t|=a&r.p;f|=a&r.q;}
        }
        if((t|f)==was)return true;
    }
}
bool prove(Word yes,Word no,int d){
    ++visits;
    if(!close(yes,no))return true;
    if(!d)return false;
    for(Word b=1;b;b<<=1)
        if(!((yes|no)&b) && prove(yes,no|b,d-1) && prove(yes|b,no,d-1))return true;
    return false;
}
bool safe(int x,int dest){
    Word t=bit(x);
    for(auto c:db){
        if(!((c.p|c.q)&t))continue;
        int y=(c.p&t)?dest:-dest;
        if(y==129)continue;
        c.p&=~t;c.q&=~t;
        if(y!=-129)(y>0?c.p:c.q)|=bit(y);
        if(c.p&c.q)continue;
        if(!prove(c.q,c.p,abs(dest)==129?2:1))return false;
    }
    return true;
}
int main(){
    string p,h;int n,m;
    if(!(cin>>p>>h>>n>>m)||n!=128||m!=545)throw runtime_error("expected example");
    for(int i=0;i<m;i++){
        Row r={0,0};
        for(int j=0;j<3;j++){
            int x;if(!(cin>>x)||!x||abs(x)>128)throw runtime_error("literal");
            (x>0?r.p:r.q)|=bit(x);
        }
        int end;if(!(cin>>end)||end)throw runtime_error("row");
        db.push_back(r);
    }
    int ok=0,total=0;
    for(int i=1;i<=128;i++)for(int j=-129;j<=129;j++)if(j && abs(j)!=i){
        ok+=safe(i,j);++total;
    }
    cout<<total<<" "<<ok<<" "<<visits<<"\n";
    return ok?1:0;
}
