"""Source checker for the combined-mode control projection in Search.v."""
import ast,hashlib,re,json
from pathlib import Path

U="benchmarks/unified/locklab.cpp"
N="solvers/engine/solver/locklab.cpp"
V="solvers/engine/variants.py"
PINS={U:"c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b",
      N:"ff9b3f60cbe86560585db3106ab73d7d9c1a2f68381db75e3d23cfa4ec607325",
      V:"c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86"}

def need(ok,msg):
    if not ok: raise ValueError(msg)

def parse(text):
    """Small statement parser. Conditions and actions are lowered only by recognized
    templates below. No elaboration of C++ operator overloads or preprocessing."""
    text=re.sub(r'//[^\n]*','',text)
    text=re.sub(r'"[^"]*"','STR',text)
    text=re.sub(r'\s+','',text)
    def stmt(i):
        if text[i]=='{':
            seq=[]; i+=1
            while text[i]!='}':
                t,i=stmt(i); seq.extend(t)
            return seq,i+1
        for k in ['if','for']:
            if text.startswith(k+'(',i):
                p=i+len(k)+1; j=p; depth=1
                while depth:
                    depth+=(text[j]=='(')-(text[j]==')'); j+=1
                block,end=stmt(j)
                return [(k,text[p:j-1],block)],end
        j=text.index(';',i)
        return [('do',text[i:j],[])],j+1
    block,end=stmt(0)
    need(end==len(text),'unparsed tail')
    return block

def matched(root):
    """Run the pinned in-memory source builder, stopping before its compiler call."""
    base=root/"solvers/engine"
    path=base/"variants.py"
    code=path.read_bytes()
    need(hashlib.sha256(code).hexdigest()=="c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86","variant hash")
    need(hashlib.sha256((base/"legacy/pairpass.py").read_bytes()).hexdigest()==
         "1537599a167a4612318398861731d9fd32d6244db61407c93154781ada59e6aa","pair source hash")
    mod=ast.parse(code)
    fn=[f for f in mod.body if isinstance(f,ast.FunctionDef)]
    need([f.name for f in fn]==["snippet","build"] and isinstance(fn[-1].body[-1],ast.With),"builder shape")
    fn[-1].body[-1]=ast.Return(value=ast.Name(id="src",ctx=ast.Load()))
    unit=ast.fix_missing_locations(ast.Module(body=fn,type_ignores=[]))
    env={"__builtins__":{"next":next,"isinstance":isinstance,"str":str,"int":int},"ROOT":base,"ast":ast}
    exec(compile(unit,"<pinned matched builder>","exec"),env)
    return env["build"]("matched")


def flatten(tree,context=()):
    for j,(kind,t,sub) in enumerate(tree):
        addr=context+(j,)
        yield ('.'.join(map(str,addr)), kind, t)
        yield from flatten(sub,addr)

def body(src,native):
    h="bool search(State s,int depth) {"
    if native:
        h+=" bool result=body(s,depth); if(!result)++stats[DEAD]; return result; } bool body(State s,int depth) {"
    need(src.count(h)==1,"unexpected search wrapper")
    need("enum Mode { RESTART, RETAIN, LOCAL, LINKS_ONLY, COMBINED };" in src,"mode order")
    return src[src.index(h)+len(h)-1:src.index('bool solve() {')].strip()

# Each row fixes the control address and kind. Only captured leaves may vary.
SCHEMA="""\
0 do ++stats[NODES]
1 do stats[MAXDEPTH]=std::max(stats[MAXDEPTH],Word(depth))
2 do ?
3 for ;;
3.0 if found||accept(s.v)
3.0.0 do returntrue
3.1 if s.k==used
3.1.0 do returnfalse
3.2 do Rankingr=rank(s,mode>=LOCAL)@@Rankingr=rank(s,mode>=LOCAL,IMPROVED&&!root&&mode==COMBINED)
3.3 if !r.count
3.3.0 do returnfalse
3.4 do boolagain=false
3.5 do Statezero,one
3.6 for ?
3.6.0 do Bt=bit(r.order[j])
3.6.1 do Statea=s,b=s
3.6.2 do ++stats[PROBES]
3.6.3 do boolleft=extend(a,t,0,true)
3.6.4 if found
3.6.4.0 do returntrue
3.6.5 do ++stats[PROBES]
3.6.6 do boolright=extend(b,t,t,true)
3.6.7 if found
3.6.7.0 do returntrue
3.6.8 if ?
3.6.8.0 if tracing&&depth<3
3.6.8.0.0 do log(STR+std::to_string(low(t)+1)+STR)
3.6.8.1 do returnfalse
3.6.9 if ?
3.6.9.0 do ++stats[FAILED]
3.6.9.1 do ?
3.6.9.2 if tracing&&depth<3
3.6.9.2.0 do log(STR+std::to_string(low(t)+1)+STR+std::to_string(right)+STR)
3.6.9.3 do again=true
3.6.9.4 do break
3.6.10 if !j
3.6.10.0 do ?
3.6.10.1 do ?
3.6.11 if mode<LOCAL
3.6.11.0 do continue
3.6.12 do ?
3.6.13 do ?
3.6.14 if same
3.6.14.0 do stats[COMMON]+=pop(same)
3.6.14.1 if ?
3.6.14.1.0 do returnfalse
3.6.14.2 do again=true
3.6.14.3 do break
3.6.15 if ?
3.6.15.0 do boolchanged=false
3.6.15.1 for Btodo=both;todo;todo&=todo-1@@Btodo=both;todo;clear_first(todo)
3.6.15.1.0 do Bx=first(todo)
3.6.15.1.1 do ?
3.6.15.1.2 if std::none_of(eq.begin(),eq.end(),[&](Eqe){returne.m==row.m;})
3.6.15.1.2.0 do eq.push_back(row)
3.6.15.1.2.1 do changed=true
3.6.15.1.2.2 do ++stats[LINKS]
3.6.15.1.2.3 if tracing
3.6.15.1.2.3.0 do log(STR+std::to_string(low(t)+1)+STR+std::to_string(low(x)+1)+STR+std::to_string(row.rhs))
3.6.15.2 if changed
3.6.15.2.0 if !extend(s,0,0,true)
3.6.15.2.0.0 do returnfalse
3.6.15.2.1 do again=true
3.6.15.2.2 do break
3.7 if again
3.7.0 do continue
3.8 if mode==COMBINED&&root&&fuel&&try_repair(s,r)
3.8.0 do continue
3.9 if found
3.9.0 do returntrue
3.10 do ++stats[SPLITS]
3.11 do intv=r.order[0]
3.12 if tracing&&depth<5
3.12.0 do log(STR+std::to_string(v+1)+STR+std::to_string(depth))
3.13 do boolyes=bool(r.preferred(v))
3.14 do ?
"""

def match(pattern,t):
    m=re.fullmatch(pattern,t)
    need(m,("unsupported expression",t))
    return m.groups()

def scalar(expr):
    def emit(tree):
        if isinstance(tree,ast.BinOp):
            op={ast.BitAnd:'andb',ast.BitOr:'orb',ast.BitXor:'xorb'}.get(type(tree.op))
            need(op is not None,'operator')
            return f"{op} ({emit(tree.left)}) ({emit(tree.right)})"
        if isinstance(tree,ast.UnaryOp) and isinstance(tree.op,ast.Invert):
            return f"negb ({emit(tree.operand)})"
        if isinstance(tree,ast.Name):
            need(tree.id in ('both','t'),'mask')
            return {'both':'both s a b t i','t':'N.bit t i'}[tree.id]
        if isinstance(tree,ast.Attribute) and isinstance(tree.value,ast.Name):
            name=tree.value.id
            need(name in ('a','b','s') and tree.attr in ('k','v'),'state')
            fn='E.Stored' if tree.attr=='v' else 'Known'
            return f"{fn} {name} i"
        raise ValueError(('unsupported mask',expr))
    return emit(ast.parse(expr,mode='eval').body)

def lower(src,native):
    rows=list(flatten(parse(src)))
    schema=SCHEMA.splitlines()
    need(len(rows)==len(schema),'body length')
    for j,((addr,k,raw),line) in enumerate(zip(rows,schema)):
        loc,tag,t=line.split()
        need((addr,k)==(loc,tag),('wrong control node',j,addr,k))
        expected=t.split('@@')[-1 if native else 0]
        need(expected=='?' or raw==expected,(j,raw))
    get=lambda j:rows[j][2]
    depth,=match(r"boolroot=depth==([0-9]+)",get(2))
    limit=r"intj=0;j<std::min\(r.count,root\?(\d+):"+(
        r"\(IMPROVED&&mode==COMBINED\?(\d+):4\)" if native else r"(\d+)")+r"\);j\+\+"
    rootcap,smallcap=match(limit,get(13))
    def logic(j):
        op,=match(r'!left(&&|\|\|)!right',get(j))
        return {'&&':'andb','||':'orb'}[op]
    l,r=match(r's=left\?([ab]):([ab])',get(30))
    state={'a':'l','b':'r'}
    za,=match('zero=([ab])',get(36))
    ob,=match('one=([ab])',get(37))
    both,=match('Bboth=(.+)',get(40))
    same,=match('Bsame=(.+)',get(41))
    demand,=match(r'!extend\(s,same,([ab])\.v,true\)',get(44))
    ceiling,=match(r'mode>=LINKS_ONLY&&root&&both&&eq.size\(\)<(\d+)',get(48))
    polarity,=match(r'Eqrow\{t\|x,bool\(([ab])\.v&x\)\}',get(52))
    need(polarity=='a',"unexpected sign source")
    first= r'search\(yes\?(zero|one):(zero|one),depth\+1\)'
    pick={'zero':'fst p','one':'snd p'}
    u,v,w,z=[pick[x] for x in match('return'+first+r'\|\|'+first,get(75))]
    # Probe scores do not affect the proof. The expression shared by the
    # two builds encodes each branch of the cap selection separately.
    caps=(smallcap if native else '1','4' if native else smallcap)
    fragment=f"""Definition root (depth:nat) := Nat.eqb depth {depth}.
Definition budget (native:bool) depth := if root depth then {rootcap} else if native then {caps[0]} else {caps[1]}.
Definition decide (l r:option E.State) :=
  if {logic(24)} (negb (hit l)) (negb (hit r)) then Finish None else
  if {logic(28)} (negb (hit l)) (negb (hit r)) then Finish (if hit l then {state[l]} else {state[r]})
  else match l,r with Some a,Some b => Pass a b | _,_ => Finish None end.
Definition save (j:nat) (old:Cache) (a b:E.State) := if Nat.eqb j 0 then ({za},{ob}) else old.
Definition both (s a b:E.State) t i :=
  {scalar(both)}.
Definition same (s a b:E.State) t i :=
  {scalar(same)}.
Definition request (s a b:E.State) t : E.State :=
  fun i => if same s a b t i then Some (E.Stored {demand} i) else None.
Definition link (t i:nat) (a:E.State) := (E.Sum (N.bit t) (N.bit i), E.Stored {polarity} i).
Definition eligible (depth:nat) (q:N.DB) (w:E.Word) :=
  root depth=true /\\ active w /\\ length q < {ceiling}.
Definition preferred (yes:bool) (p:Cache) :=
  ((if yes then {u} else {v}),(if yes then {w} else {z})).
"""
    return rows,fragment

# Changes to the in-memory C++ bodies are made before parsing. These bypass
# the input pin so that the controls really test translation and comparison.
FAULTS=[
    ('depth==0','depth==1'),
    ('!left && !right','!left || !right'),
    ('!left || !right','!left && !right'),
    ('s=left?a:b','s=left?b:a'),
    ('if(!j)','if(j)'),
    ('zero=a;one=b','zero=b;one=a'),
    ('right=extend(b,t,t,true)','right=extend(b,t,0,true)'),
    ('a.k&b.k','a.k|b.k'),
    ('both&~(a.v^b.v)','both&(a.v^b.v)'),
    ('extend(s,same,a.v,true)','extend(s,same,b.v,true)'),
    ('&& root && both','&& both'),
    ('bool(a.v&x)','bool(b.v&x)'),
    ('eq.size()<256','eq.size()<255'),
    ('changed=true','changed=false'),
    ('if(again) continue','if(again) return false'),
    ('&& root && fuel','&& fuel'),
    ('yes?zero:one','yes?one:zero'),
    ('depth+1) || search','depth+1) && search'),
]

def frame(src,native):
    # Audit named state access from valid() through the end of search().
    # This is a lexical guard. It cannot detect aliasing through other objects.
    code=src[src.index("bool valid("):src.index("bool solve()")]
    expected=[
      "for("+("constauto&" if native else "auto")+"c:f)if(!((x^c.bad)&c.m))returnfalse;",
      "for(autoe:eq){",
      ("for(constauto&c:watch[2*i+test(s.v,i)]){" if native else
       "for(autoc:watch[2*i+bool(s.v&bit(i))]){"),
      "if(eq.empty())break;"]
    expected += (["if(weighted){scratch.clear();scratch.reserve(f.size());}",
        "for(std::size_tci=0;ci<f.size();++ci){","constauto&c=f[ci];",
        "for(unsignedshortcode:codes[ci].v){",
        "constWordmu=1+mass/(2*std::max(1,pop(used&~s.k)));"] if native else ["for(autoc:f){"])
    expected += ["for("+("constauto&" if native else "auto")+"c:f)if(!((s.v^c.bad)&c.m&s.k)){",
        "for("+("constauto&" if native else "auto")+"c:f){", "if(s.k==used)returnfalse;",
        "if(mode>=LINKS_ONLY&&root&&both&&eq.size()<256){",
        "if(std::none_of(eq.begin(),eq.end(),[&](Eqe){returne.m==row.m;})){",
        "eq.push_back(row);changed=true;++stats[LINKS];"]
    accesses=[]
    for row in code.splitlines():
        row=re.sub(r'"[^"]*"','STR',row.split('//')[0])
        if re.search(r'\b(f|watch|codes|eq|this|used|add|extract)\b',row):
            accesses.append(re.sub(r'\s+','',row))
    need(accesses==expected,'unexpected store access')
    signatures=["bool valid(B x) const {","bool accept(B x,bool from_probe=false) {",
      "bool reduce(State s, State& units, B& candidate) {",
      "bool extend(State& s,B assign,B values, bool capture=false) {",
      "Ranking rank(State s, bool try_separator"+(", bool one_only=false" if native else "")+") {",
      "bool refute(State s,B m,B bad,int depth) {",
      "bool safe(State input, B m, B value, bool flip, int depth) {",
      "int repair(State input, State dest, B keep, B target, int readings) {",
      "bool try_repair(State& s, const Ranking& r) {","bool search(State s,int depth) {"]
    if native:signatures.append("bool body(State s,int depth) {")
    need(all(code.count(h)==1 for h in signatures),'helper parameter drift')
    return dict(signatures=signatures,accesses=accesses)

def run(root,out):
    root=Path(root)
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    for f,pin in PINS.items():
        need(hashlib.sha256((root/f).read_bytes()).hexdigest()==pin,f)
    proof=Path(__file__).with_name('Search.v').read_text()
    expected=proof.split("(* BEGIN checked source projection *)\n")[1].split("(* END checked source projection *)")[0]
    result={}
    for name,native,src in [('Unified',False,(root/U).read_text()),('NativeMatched',True,matched(root))]:
        audit=frame(src,native)
        raw=body(src,native)
        rows,fragment=lower(raw,native)
        need(fragment==expected,('unmatched projection',name))
        failures={}
        for before,after in FAULTS:
            need(raw.count(before)==1,before)
            try:
                _,alt=lower(raw.replace(before,after),native)
            except ValueError:
                failures[before]="syntax"
                continue
            need(alt!=expected,('undetected',name,before))
            failures[before]="changed projection"
        result[name]={'nodes':len(rows),'mutations':len(failures),
                      'source_sha256':hashlib.sha256(src.encode()).hexdigest(),
                      'fragment_sha256':hashlib.sha256(fragment.encode()).hexdigest()}
        (out/(name+'.json')).write_text(json.dumps(dict(syntax=rows,controls=failures,frame=audit),indent=2,sort_keys=True)+'\n')
        (out/(name+'.txt')).write_text(fragment)
    return result

if __name__=="__main__":
    import sys
    print(run(Path(sys.argv[1]),Path(sys.argv[2])))
