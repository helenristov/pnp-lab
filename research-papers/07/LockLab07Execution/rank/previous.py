"""Rank and the two immediate search rejections, for the pinned engines."""
import ast,ctypes as ct,hashlib,json,re
from pathlib import Path

PINS={
'benchmarks/unified/locklab.cpp':'c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b',
'solvers/engine/solver/locklab.cpp':'ff9b3f60cbe86560585db3106ab73d7d9c1a2f68381db75e3d23cfa4ec607325',
'solvers/engine/solver/bits.hpp':'f0dc15ad4a78d5c57185ee50a3471b099f0f8fe0b3bd1d9030fcd3901f4d191b',
'solvers/engine/variants.py':'c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86',
'solvers/engine/legacy/pairpass.py':'1537599a167a4612318398861731d9fd32d6244db61407c93154781ada59e6aa'}

def need(c,s):
    if not c:raise ValueError(s)
def sha(b):return hashlib.sha256(b).hexdigest()

def project_native(raw,variants,pairs):
    # Execute exactly the pinned source replacements, without importing its
    # solver or building a shared object. "matched" never uses the bridge.
    snippet=next(ast.literal_eval(s.value) for s in ast.parse(pairs).body
                 if isinstance(s,ast.Assign) and s.targets[0].id=='PASS')
    def load(file,tag):
        need((file,tag)==('pairpass.py','PASS'),'snippet')
        return snippet
    fn=next(s for s in ast.parse(variants).body if isinstance(s,ast.FunctionDef) and s.name=='build')
    need(ast.unparse(fn.body[1].targets[0])=='src' and isinstance(fn.body[-1],ast.With),'variant')
    env={'__builtins__':{},'m':'matched','src':raw,'str':str,'int':int,'snippet':load}
    exec(compile(ast.Module(body=fn.body[2:-1],type_ignores=[]),'rank_variant','exec'),env)
    return env['src']

def check_smt(script):
    z=ct.CDLL('libz3.so.4')
    v=ct.c_void_p
    for nm,t,a in [('mk_config',v,[]),('mk_context',v,[v]),('del_context',None,[v]),
                  ('del_config',None,[v]),('eval_smtlib2_string',ct.c_char_p,[v,ct.c_char_p])]:
        f=getattr(z,'Z3_'+nm);f.argtypes=a;f.restype=t
    cfg=z.Z3_mk_config();context=z.Z3_mk_context(cfg)
    try:return z.Z3_eval_smtlib2_string(context,script.encode()).decode().strip()
    finally:z.Z3_del_context(context);z.Z3_del_config(cfg)

def clean(s):
    return re.sub(r'\s+','',re.sub(r'//[^\n]*','',s))
def field(p,s):
    hits=re.findall(p,s);need(len(hits)==1,p)
    return hits[0]

def decode(s):
    table={'s.k':'k','s.v':'v','c.m':'m','c.bad':'bad','x':'x','u':'u'}
    def rec(e):
        if isinstance(e,(ast.Name,ast.Attribute)):return table[ast.unparse(e)]
        if isinstance(e,ast.BinOp):
            op={ast.BitAnd:'bvand',ast.BitXor:'bvxor',ast.BitOr:'bvor'}[type(e.op)]
            return '('+op+' '+rec(e.left)+' '+rec(e.right)+')'
        if isinstance(e,ast.UnaryOp) and isinstance(e.op,ast.Invert):return '(bvnot '+rec(e.operand)+')'
        raise ValueError('unsupported rank expression')
    return rec(ast.parse(s,mode='eval').body)

def project(src,native):
    body=src[src.index('Ranking rank('):src.index('bool refute(')]
    full=clean(src)
    loop=clean(body)
    check='for(std::size_tci=0;ci<f.size();++ci){constauto&c=f[ci];' if native else 'for(autoc:f){'
    need(loop.count(check)==1,'row coverage')
    hit,rest,append=field(re.escape(check)+r'if\(([^;]+)\)continue;Bu=([^;]+);if\(!u\)continue;r.active\|=([^;]+);',loop)
    need('intorder[WIDTH]{},count=0;Bactive=0;' in full and 'Rankingr;intunresolved=0;' in loop,'rank init')
    need('Bused=0,answer=0;' in full and full.count('f.push_back(')==1,'used init')
    used=field(r'voidadd\(Clausec\)\{f\.push_back\(c\);used\|=([^;]+);',full)
    valid=field(r'boolvalid\(Bx\)const\{for\((?:constauto&|auto)c:f\)if\(!\(([^;]+)\)\)returnfalse;returntrue;\}',full)
    need('boolaccept(Bx,boolfrom_probe=false){if(!valid(x))returnfalse;' in full,'accept')
    suffix=',IMPROVED&&!root&&mode==COMBINED' if native else ''
    need('for(;;){if(found||accept(s.v))returntrue;if(s.k==used)returnfalse;Rankingr=rank(s,mode>=LOCAL'+suffix+');if(!r.count)returnfalse;' in full,'search gate')
    step='clear_first(a)' if native else 'a&=a-1'
    need('for(Ba=r.active;a;'+step+')r.order[r.count++]=low(a);' in loop,'enumeration')
    fields=[clean(l) for l in body.splitlines() if re.search(r'r\.(?:active|order|count)\b',l)]
    need(len(fields)==(11 if native else 8),'rank inventory')
    need(loop.count('r.count++')==1 and 'std::sort(r.order,r.order+r.count,' in loop,'sort')
    if native:
        need('if(r.count>1)std::iter_swap(r.order,std::min_element(r.order,r.order+r.count,better));' in loop,'min element')
    need('if(try_separator&&r.count>=6&&unresolved<=2*r.count){' in loop,'swap domain')
    need('intbest=r.count-1,where=0;for(intj=0;j<r.count;j++){intx=largest_piece(r.active^bit(r.order[j]),adj);if(x<best){best=x;where=j;}}if(where){std::swap(r.order[where],r.order[0]);' in loop,'swap')
    return dict(fields=fields,hit=decode(hit),rest=decode(rest),append=decode(append),
                used=decode(used),valid=decode(valid),source_sha256=sha(src.encode()))

def verify(w,p,out):
    sort=f'(_ BitVec {w})'
    z=f'(_ bv0 {w})'
    head='(set-logic QF_BV)\n'+''.join(f'(declare-const {name} {sort})\n' for name in ('m','bad','k','v','x','a','old'))
    # x agrees with known positions. The projected row's update is one
    # application of the C++ loop at arbitrary prior mask old.
    row=head+f"""(define-fun u () {sort} {p['rest']})
(define-fun hit () Bool (distinct {p['hit']} {z}))
(define-fun active () {sort} (ite (or hit (= u {z})) old (bvor old {p['append']})))
(define-fun used () {sort} (bvor old {p['used']}))
(define-fun valid () Bool (distinct {p['valid']} {z}))
(define-fun good () Bool (distinct (bvand m (bvxor v bad)) {z}))
(define-fun fit () Bool (= (bvand k (bvxor v x)) {z}))
"""
    st=f"""(and (= hit (distinct (bvand (bvand k m) (bvxor bad v)) {z}))
(= u (bvand m (bvnot k))) (= used (bvor old m))
(= active (bvor old (ite hit {z} (bvand m (bvnot k)))))
(= valid (distinct (bvand m (bvxor x bad)) {z}))
(=> (and fit valid (or (= k used) (= active {z}))) good))"""
    outcomes={}
    def runone(name,decl,goal,expected):
        script=decl+'(assert (not '+goal+'))\n(check-sat)\n'
        (out/f'rank_{w}_{name}.smt2').write_text(script)
        ans=check_smt(script);need(ans==expected,(w,name,ans));outcomes[name]=ans
    runone('row',row,st,'unsat')
    runone('mutant_row',row.replace('(bvor old u)','old'),st,'sat')
    # Evaluate the native limb and scalar clear operations at arbitrary a.
    def cut(v):return f'(bvand {v} (bvsub {v} (_ bv1 {64 if w==256 else w})))'
    def first(v):return f'(bvand {v} (bvneg {v}))'
    if w==256:
        def trans(op):
            pieces=[]
            for i in range(4):
                b=f'((_ extract {64*i+63} {64*i}) a)'
                prefix=f'(= ((_ extract {i*64-1} 0) a) (_ bv0 {64*i}))' if i else 'true'
                pieces.append(f'(ite {prefix} {op(b)} {b if op==cut else "(_ bv0 64)"})')
            return '(concat '+' '.join(reversed(pieces))+')'
    else:
        def trans(op):return op('a')
    step=head+f"""(define-fun chosen () {sort} {trans(first)})
(define-fun tail () {sort} {trans(cut)})
"""
    spec=f"""(=> (distinct a {z})
(and (distinct chosen {z}) (= (bvand chosen (bvsub chosen (_ bv1 {w}))) {z})
(= (bvand a chosen) chosen)
(= (bvand tail chosen) {z}) (= (bvor tail chosen) a)))"""
    runone('enumerate',step,spec,'unsat')
    runone('mutant_enumerate',step.replace(trans(cut),'a'),spec,'sat')
    return outcomes

def run(root,out):
    contents=[]
    for p,d in PINS.items():
        b=(root/p).read_bytes();need(sha(b)==d,p);contents.append(b.decode())
    unified,native,bits,variants,pairs=contents
    matched=project_native(native,variants,pairs)
    b=clean(bits)
    need('returnm.d[0]?0:m.d[1]?1:m.d[2]?2:3;' in b and 'Word&x=m.d[limb(m)];x&=x-1;' in b,'limb')
    need('return64*i+__builtin_ctzll(m.d[i]);' in b and
         'returnWord(m)?__builtin_ctzll(Word(m)):64+__builtin_ctzll(Word(m>>64));' in clean(unified)
         and 'return__builtin_ctzll(m);' in clean(unified),'low')
    a=project(unified,False);b=project(matched,True)
    (out/'projection.json').write_text(json.dumps(dict(unified=a,matched=b),sort_keys=True,indent=2)+'\n')
    return {'queries':{str(w):verify(w,b if w==256 else a,out) for w in (64,128,256)},
            'builds':{'unified':a['source_sha256'],'matched':b['source_sha256']}}
