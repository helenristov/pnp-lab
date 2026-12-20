"""Translation and executable cross-checks of the existing extraction loops."""
import ast,hashlib,json,subprocess,re
from pathlib import Path
from tempfile import TemporaryDirectory

U="benchmarks/unified/locklab.cpp"
N="solvers/engine/solver/locklab.cpp"
V="solvers/engine/variants.py"
H="solvers/engine/solver/bits.hpp"
PINS={U:"c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b",
      N:"ff9b3f60cbe86560585db3106ab73d7d9c1a2f68381db75e3d23cfa4ec607325",
      V:"c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86",
      H:"f0dc15ad4a78d5c57185ee50a3471b099f0f8fe0b3bd1d9030fcd3901f4d191b",
      "solvers/engine/legacy/pairpass.py":"1537599a167a4612318398861731d9fd32d6244db61407c93154781ada59e6aa"}
MATCHED="b7fae9d7d189f62185d297da02c849f9f06a7886d0fc80ad8d9c1428af828bce"
BODY="b8d002a28d1636e6143e6caeb9585bb43ca17cdc557a7c6251009a1f09ed3740"

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(x):return hashlib.sha256(x).hexdigest()
def matched(root):
    # Stop at the instant the pinned builder has generated the source.
    fs=[x for x in ast.parse((root/V).read_bytes()).body if isinstance(x,ast.FunctionDef)]
    need([f.name for f in fs]==['snippet','build'] and isinstance(fs[1].body[-1],ast.With),'builder')
    fs[1].body[-1]=ast.Return(value=ast.Name(id='src',ctx=ast.Load()))
    env={'ROOT':(root/V).parent,'ast':ast,'__builtins__':{
        'next':next,'isinstance':isinstance,'str':str,'int':int}}
    exec(compile(ast.fix_missing_locations(ast.Module(body=fs,type_ignores=[])),'<builder>','exec'),env)
    x=env['build']('matched')
    need(sha(x.encode())==MATCHED,'unexpected matched source')
    return x

def body(src):
    need(src.count('void extract() {')==1 and src.count('bool valid(')==1,'method boundary')
    m=src.split('void extract() {')[1].split('bool valid(')[0]
    return re.sub(r'\s+','',re.sub(r'//[^\n]*','',m.replace('const auto& c:f','auto c:f')))

def generate(s):
    def one(rx):
        matches=re.findall(rx,s)
        need(len(matches)==1,rx)
        return matches[0]
    y,z=one(r'unsignedidx=bool\(w&a\)\+(\d+)\*bool\(w&b\)\+(\d+)\*bool\(w&d\);')
    a,b=one(r'if\(\(pattern&(0x\w+)\)==\1\)eq.push_back\(\{support,true\}\);if\(\(pattern&(0x\w+)\)==\2\)eq.push_back')
    lo,hi=one(r'for\(unsignedpattern:\{(\d+)u,(\d+)u\}\)')
    need('eq.push_back({m,pattern=='+hi+'u})' in s,'signed link')
    count=one(r'for\(unsignedw=0;w<(\d+);w\+\+\)')
    start,stop,factor=map(int,one(r'for\(unsignedj=(\d+);j<=(\d+);j\*=(\d+)\)'))
    need(start>0 and factor>1 and stop==start*factor*factor,'lane loop')
    bad=one(r'Bbad=\(w&(\d+)\?a:0\)\|\(w&(\d+)\?b:0\)\|\(w&(\d+)\?d:0\);')
    need(tuple(map(int,bad))==(start,start*factor,stop),'bit selectors')
    x0,x1,x2=[int(v).bit_length()-1 for v in bad]
    offsets=';'.join(str(t) for t in range(int(count)))
    return f"""Definition index (p:I.Pattern) := let '(x,y,z):=p in
  weight x + {y} * weight y + {z} * weight z.
Definition constant (z:option nat) (rhs:bool) :=
  match z with
  | Some _ => if rhs then {int(a,16)} else {int(b,16)}
  | None => if rhs then {hi} else {lo}
  end.
Definition locations := [{offsets}].
Inductive Lane := First | Second | Third.
Definition shift (d:Lane) := match d with First=>{start} | Second=>{start*factor} | Third=>{stop} end.
Definition expand (i j k w:nat) : E.Word :=
  fun t => (Nat.testbit w {x0} && Nat.eqb t i) ||
           (Nat.testbit w {x1} && Nat.eqb t j) ||
           (Nat.testbit w {x2} && Nat.eqb t k).
"""

# Coordinates 0..5 are ordered physical positions varying by width.
def spread(m,p):
    return sum(1<<i for j,i in enumerate(indices(m)) if p>>j&1)
def indices(m):
    return [i for i in range(6) if m>>i&1]
def reference(rows):
    out=list(rows); eq=[]
    for arity in (3,2):
        groups={}
        for m,b in out:
            if m.bit_count()==arity:groups.setdefault(m,set()).add(b)
        for m in sorted(groups):
            forbidden=groups[m]
            if arity==3:
                for rhs in (1,0):
                    if all(spread(m,p) in forbidden for p in range(8) if p.bit_count()%2!=rhs):
                        eq.append((m,rhs))
                for p in range(8):
                    b=spread(m,p)
                    if b not in forbidden:continue
                    for t in indices(m):
                        bit=1<<t
                        if not b&bit and b+bit in forbidden:out.append((m-bit,b))
            else:
                for rhs in (0,1):
                    if all(spread(m,p) in forbidden for p in range(4) if p.bit_count()%2!=rhs):
                        eq.append((m,rhs))
    return out,eq

def cases():
    for m in (33,37):
        num=1<<m.bit_count()
        for mask in range(1<<num):
            yield [(m,spread(m,i)) for i in reversed(range(num)) if mask>>i&1 for _ in range(2)]
    # Mix overlapping supports in interleaved, nonsorted order. Both copied
    # and newly appended pairs contribute to the second pass.
    for t in range(128):
        rows=[(0,0),(32,32)]
        for p in range(8):
            for m in (42,3,7,49,33,21,13,34,35,38,48,26,12):
                if p >= 1<<m.bit_count():continue
                seed=((t+7)*(m+11)+43*p+17*(t^p))%97
                rows.extend([(m,spread(m,p))]*(2 if seed<8 else int(seed<43)))
        yield rows[t%11:]+rows[:t%11]

DRIVER=r'''
#include <iostream>
#include <cassert>
static B physical(unsigned code){
    const int slots[6]={0,1,WIDTH/2-1,WIDTH/2,WIDTH-2,WIDTH-1};
    B v=0; for(int i=0;i<6;i++)if((code>>i)&1)v|=bit(slots[i]); return v;
}
int main(){
    unsigned size,nout,neq,m,b,done=0;
    while(std::cin>>size>>nout>>neq){
        Engine e; e.mode=COMBINED;
        for(unsigned j=0;j<size;j++){std::cin>>m>>b; e.add({physical(m),physical(b)});}
        e.extract();
        assert(e.f.size()==nout && e.eq.size()==neq);
        for(auto c:e.f){std::cin>>m>>b; assert(c.m==physical(m) && c.bad==physical(b));}
        for(auto h:e.eq){std::cin>>m>>b; assert(h.m==physical(m) && h.rhs==bool(b));}
        assert(std::cin); ++done;
    }
    std::cout<<done;
}
'''
def run(root,out):
    for f,h in PINS.items():need(sha((root/f).read_bytes())==h,f)
    u=(root/U).read_text()
    n=matched(root)
    folded=body(u)
    need(body(n)==folded and sha(folded.encode())==BODY,'method equality')
    book=Path(__file__).with_name('Extract.v').read_text()
    projected=generate(folded)
    need(projected==book.split('(* BEGIN values *)\n')[1].split('(* END values *)')[0],'Coq translation')
    changes=0
    for before,after in [('0x69','0x68'), ('0x96','0x97'), ('2*bool(w&b)','3*bool(w&b)'),
        ('4*bool(w&d)','2*bool(w&d)'),('w<8','w<7'),('{6u,9u}','{5u,9u}'),
        ('j*=2','j*=3'), ('w&4?d','w&1?d'), ('pattern==9u','pattern==6u')]:
        need(before in folded,before)
        try:changed=generate(folded.replace(before,after))!=projected
        except ValueError:changed=True
        need(changed,before)
        changes+=1
    data=[]; added=0; equations=0
    for rows in cases():
        result,eq=reference(rows)
        data.append(' '.join(map(str,[len(rows),len(result),len(eq)]+[x for p in rows+result+eq for x in p])))
        added+=len(result)-len(rows)
        equations+=len(eq)
    inp=('\n'.join(data)+'\n').encode()
    stats={}
    with TemporaryDirectory() as d:
        wd=Path(d)
        (wd/'bits.hpp').write_bytes((root/H).read_bytes())
        for width,source in [(64,u),(128,u),(256,n)]:
            src=source+'\n'+DRIVER
            (wd/'check.cc').write_text(src)
            subprocess.run(['g++','-std=c++17','-O1']+(['-DWIDE'] if width==128 else [])+
                           ['check.cc','-o','check'],check=True,cwd=wd,capture_output=True)
            q=subprocess.run([str(wd/'check')],input=inp,check=True,cwd=wd,capture_output=True)
            need(int(q.stdout)==len(data),'driver count')
            stats[str(width)]={'driver_sha256':sha(src.encode()),'cases':len(data),
                 'appended_pairs':added,'equations':equations}
    (out/'generated.txt').write_text(projected)
    return {'normalized_body_sha256':BODY,'matched_sha256':MATCHED,'widths':stats,
            'transcript_sha256':sha(inp),'changed_expressions':changes,
            'coq_source_sha256':sha(book.encode())}
