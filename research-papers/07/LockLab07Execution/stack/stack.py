"""Recover stack controls from pinned C++ and test the search body against scripted callbacks."""
from pathlib import Path
import re, runpy, json, subprocess, hashlib, tempfile
HERE=Path(__file__).resolve().parent
def need(b,msg):
    if not b: raise ValueError(msg)
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

# The parent search checker validates the enclosing control schema. Decode
# both policy-specific limits together to avoid filling in the unused limit.
def lower(programs):
    t=[{p:x for p,k,x in tree} for tree in programs]
    def eq(k):
        need(t[0][k]==t[1][k],k)
        return t[0][k]
    def capture(pattern,s):
        m=re.fullmatch(pattern,s)
        need(m is not None,s)
        return m.groups()
    root,=capture(r"boolroot=depth==(\d+)",eq('2'))
    loop=r'intj=0;j<std::min\(r.count,root\?(\d+):'
    end=r'\);j\+\+'
    top,small=capture(loop+r'(\d+)'+end,t[0]['3.6'])
    above,one,base=capture(loop+r'\(IMPROVED&&mode==COMBINED\?(\d+):(\d+)\)'+end,t[1]['3.6'])
    need(top==above and small==base,'budget')
    lv,=capture(r'boolleft=extend\(a,t,(0|t),true\)',eq('3.6.3'))
    rv,=capture(r'boolright=extend\(b,t,(0|t),true\)',eq('3.6.6'))
    literal={'0':'false','t':'true'}
    a,=capture('zero=([ab])',eq('3.6.10.0'))
    b,=capture('one=([ab])',eq('3.6.10.1'))
    need(eq('3.6.10')=='!j' and eq('3.7')=='again' and eq('3.7.0')=='continue','restart')
    need(eq('3.6.8')=='!left&&!right' and eq('3.6.8.1')=='returnfalse','conflict')
    need(eq('3.6.9')=='!left||!right' and eq('3.6.9.1')=='s=left?a:b','one survived')
    for loc in ['3.6.4','3.6.7','3.9']:
        need(eq(loc)=='found' and eq(loc+'.0')=='returntrue','capture')
    need(eq('3.6.14.1.0')=='returnfalse' and eq('3.6.15.2.0.0')=='returnfalse','failed restart')
    for path,start in [('3.6.9',3),('3.6.14',2),('3.6.15.2',1)]:
        need(eq(path+'.'+str(start))=='again=true' and eq(path+'.'+str(start+1))=='break','restart')
    select={'one':'snd p','zero':'fst p'}
    call=r'search\(yes\?(zero|one):(zero|one),depth\+1\)'
    x,y,v,w=[select[a] for a in capture('return'+call+r'\|\|'+call,eq('3.14'))]
    return f"""Definition cap (native:bool) (d:nat) := if Nat.eqb d {root} then {top} else if native then {one} else {small}.
Definition left (i:nat) := N.ask i {literal[lv]}.
Definition right (i:nat) := N.ask i {literal[rv]}.
Definition update (j:nat) (p:L.Cache) (a b:E.State) :=
  if Nat.eqb j 0 then ({a},{b}) else p.
Definition first (yes:bool) (p:L.Cache) := if yes then {x} else {y}.
Definition second (yes:bool) (p:L.Cache) := if yes then {v} else {w}.
Definition push d yes p q k :=
  M (Start (S d) (first yes p)) q ((S d,second yes p)::k).
Definition resume (b:bool) d v q k :=
  if b then M (Ret true) q k else M (Start d v) q k.
Definition restart d (o:option E.State) :=
  match o with Some u => Start d u | None => Ret false end.
"""
# Only the body of search comes from production. Inputs to the missing
# helpers below are scripted and the fake state width is deliberately small.
DRIVER=r"""
#include <algorithm>
#include <vector>
#include <iostream>
#include <string>
using B=unsigned; using Word=unsigned;
constexpr unsigned IMPROVED=1;
enum Mode { RESTART,RETAIN,LOCAL,LINKS_ONLY,COMBINED };
enum Stat { NODES,MAXDEPTH,PROBES,FAILED,COMMON,LINKS,SPLITS,DEAD };
struct State {B k=0,v=0;};
struct Eq {B m; bool rhs;};
B bit(int i){return 1u<<i;}
int low(B x){return __builtin_ctz(x);}
int pop(B x){return __builtin_popcount(x);}
void clear_first(B& x){x&=x-1;}
B first(B x){return x&-x;}
struct Ranking {int order[4],count=0; B pref; B preferred(int i){return bit(i)&pref;}};
struct Harness {
 int mode=COMBINED,fuel=1; B used=7, pref=0;
 int variant=0,target=0,visits=0,requests=0;
 bool found=false,tracing=false;
 std::vector<Eq> eq;
 Word stats[8]{};
 void log(std::string){}
 bool accept(B v){
    if(++visits>40)throw 1;
    std::cout<<" a"<<v;
    return visits==target;
 }
 Ranking rank(State s,bool,bool=false) {
    Ranking r{}; r.pref=pref;
    for(int j=0;j<3;j++) if(!(s.k&bit(j)))r.order[r.count++]=j;
    std::cout<<" k"<<s.k;
    return r;
 }
 bool try_repair(State& s,Ranking){
    if(variant!=6)return false;
    fuel=0; s={7,5};return true;
 }
 bool extend(State& s,B m,B v,bool){
    ++requests; std::cout<<" e"<<m<<"_"<<v;
    if((variant==1&&requests==1)||(variant==2&&requests==2))found=true;
    if(variant==3 || (variant==4&&requests==1)||(variant==5&&requests==2))return false;
    s.k|=m; s.v|=v&m;
    if((variant==7||variant==8)&&requests<=2){s.k|=2; s.v|=2;}
    if((variant==9||variant==10)&&requests<=2){s.k|=2; if(v)s.v|=2;}
    if(requests==3 && (variant==7||variant==8||variant==9||variant==10)){
       if(variant==7||variant==9) return false;
       s.k=7; s.v=6;
    }
    return true;
 }
 @BODY@
};
int main(){
 for(int variant=0;variant<=10;variant++) for(int p=0;p<8;p++)
  for(int target=0;target<=(variant==0?16:0);target++){
    Harness h; h.variant=variant; h.pref=p; h.target=target;
    std::cout<<variant<<":"<<p<<":"<<target;
    bool r=h.search(State{},0);
    std::cout<<" r"<<r<<" d"<<h.stats[MAXDEPTH]<<" n"<<h.stats[NODES]<<" l"<<h.eq.size()<<"\n";
  }
}
"""
def expected(native,variant,p,target):
    events=[]; depth=0; nodes=0; visits=0; requests=0; links=0
    def accept(v):
        nonlocal visits
        visits+=1
        events.append("a"+str(v))
        return visits==target
    def extend(m,v):
        nonlocal requests
        requests+=1
        events.append(f"e{m}_{v}")
    def descend(d,k,v):
        nonlocal depth,nodes,links
        nodes+=1; depth=max(depth,d)
        while True:
            if accept(v):return True
            if k==7:return False
            events.append(f"k{k}")
            order=[m for m in (1,2,4) if not k&m]
            if requests==0 and variant in (1,2,3,4,5,7,8,9,10):
                extend(1,0)
                if variant==1:return True
                extend(1,1)
                if variant==2:return True
                if variant==3:return False
                if variant in (4,5): k=1; v=int(variant==4); continue
                if variant<9: extend(2,2)
                else: links=1; extend(0,0)
                if variant in (7,9):return False
                k=7;v=6
                continue
            cap=10 if not d else 1 if native else 4
            for t in order[:cap]:extend(t,0);extend(t,t)
            if variant==6: k=7;v=5;continue
            t=order[0]
            return descend(d+1,k|t,v|(p&t)) or descend(d+1,k|t,v|(t^(p&t)))
    r=descend(0,0,0)
    return ' '.join([f'{variant}:{p}:{target}']+events+[f'r{int(r)}',f'd{depth}',f'n{nodes}',f'l{links}'])

def scripted(src,native):
    body=src[src.index('bool search(State s,int depth) {'):src.index('bool solve() {')]
    unit=DRIVER.replace('@BODY@',body)
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'callbacks'
        subprocess.run(['g++','-O1','-std=c++17','-x','c++','-','-o',str(exe)],
                       check=True,text=True,input=unit)
        rows=subprocess.check_output([str(exe)],text=True,timeout=10).splitlines()
    table=[expected(native,v,p,t) for v in range(11) for p in range(8)
           for t in range(17 if v==0 else 1)]
    need(len(rows)==len(table),'harness count')
    for r,e in zip(rows,table):need(r==e,(r,e))
    return {'calls':len(rows),'driver_sha256':digest(unit),'events_sha256':digest('\n'.join(rows))}

FAULTS=[
 ('yes?one:zero,depth+1) || search(yes?zero:one','yes?zero:one,depth+1) || search(yes?one:zero'),
 ('if(found || accept(s.v)) return true','if(found || accept(s.v)) continue'),
 ('if(found) return true;', 'if(found) return false;'),
 ('if(found) return true;', 'if(found) continue;'),
 ('if(again) continue;', 'if(again) return false;'),
 ('if(mode==COMBINED && root && fuel && try_repair(s,r)) continue;',
  'if(mode==COMBINED && root && fuel && try_repair(s,r)) return false;'),
 ('if(!left && !right)', 'if(!left || !right)'),
 ('zero=a;one=b;', 'zero=b;one=a;'),
 ('left=extend(a,t,0,true)','left=extend(a,t,t,true)'),
 ('right=extend(b,t,t,true)','right=extend(b,t,0,true)'),
 ('depth+1) || search', 'depth+1) && search'),
 ('depth+1) || search', 'depth) || search'),
 ('depth==0','depth==1'),('&& root && both','&& both'),
 ('for(;;) {','for(;;) { return false;'),
 ('if(changed) {','if(changed) { return false;'),
 ('if(!extend(s,same,a.v,true))','if(extend(s,same,a.v,true))'),
 ('if(!j)','if(j)'),
 ('if(s.k==used) return false;', 'if(s.k==used) return true;')
]
def run(root,out):
    m=runpy.run_path(str(HERE.parent/'search'/'search.py'))
    sources=[(root/m['U']).read_text(),m['matched'](root)]
    need('#define IMPROVED 1' in sources[1],'native switch')
    previous=(HERE.parent/'search'/'Search.v').read_text()
    original=previous.split('(* BEGIN checked source projection *)\n')[1].split('(* END checked source projection *)')[0]
    generated=(HERE/'Stack.v').read_text().split('(* BEGIN lowered controls *)\n')[1].split('(* END lowered controls *)')[0]
    raw=[m['body'](src,bool(i)) for i,src in enumerate(sources)]
    pairs=[m['lower'](code,bool(i)) for i,code in enumerate(raw)]
    trees=[v[0] for v in pairs]
    need(lower(trees)==generated and all(v[1]==original for v in pairs),'generated code')
    (out/'lowered.txt').write_text(generated)
    records={}
    for i,src in enumerate(sources):
        name=['Unified','NativeMatched'][i]
        record=scripted(src,bool(i))
        controls=[]
        for old,new in FAULTS:
            need(old in raw[i],old)
            altered=raw[i].replace(old,new,1)
            try:
                nodes,fragment=m['lower'](altered,bool(i))
                items=trees.copy(); items[i]=nodes
                difference=fragment!=original or lower(items)!=generated
            except ValueError: difference=True
            need(difference,old)
            controls.append([old,new])
        record.update(rejections=len(controls),source_sha256=digest(src),statement_count=len(trees[i]))
        records[name]=record
        (out/(name+'.json')).write_text(json.dumps(dict(cases=record,controls=controls),indent=2)+'\n')
    return records

