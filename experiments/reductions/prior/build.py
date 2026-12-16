"""Build the search engine and an independently implemented split-tree checker."""
from pathlib import Path
import subprocess as sp,os,sys
HOME=Path(__file__).resolve().parent
def build(path):
    path=Path(path).resolve()
    path.mkdir(parents=True,exist_ok=True)
    cxx=os.environ.get('CXX','c++')
    # Alter only I/O and record all models at fully assigned leaves.
    s=(HOME/'branches.cpp').read_text().split('int main(){')[0]
    s=s.replace('U visits=0','vector<string> models; U visits=0')
    s=s.replace('cert.push_back(-1);','string m;for(int j=1;j<=n;j++)m+=value[j]>0?\'1\':\'0\';models.push_back(m);cert.push_back(-1);')
    s+='''int main(){
    ios::sync_with_stdio(false); cin.tie(nullptr);
    static_assert(sizeof(Row)==12);vector<Row> f(1080);
    while(cin.read(reinterpret_cast<char*>(f.data()),12*1080)){
      for(auto t:f)for(int l:t)if(l==0||l < -81 || l>81)return 3;
      Run solver(81,0,4,512,f);
      bool ok=solver.walk(0);
      if(!ok)cout<<"OPEN";
      else {
        cout<<solver.visits;
        for(int v:solver.cert) cout<<' '<<v;
        for(auto& s:solver.models) cout<<' '<<s;
      }
      cout<<endl;
    }
    return cin.gcount()!=0;
}
'''
    (path/'local.cpp').write_text(s)
    for src,name in [(path/'local.cpp','local'),(HOME/'check.cpp','check')]:
        sp.run([cxx,'-O3','-std=c++17',str(src),'-o',str(path/name)],check=True)
    return path
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'build')
