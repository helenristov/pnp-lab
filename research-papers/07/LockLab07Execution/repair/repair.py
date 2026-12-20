"""Check four complete method trees and regenerate their Coq bit operands."""
import hashlib, json, re, runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
P=runpy.run_path(str(HERE.parent/'search'/'search.py'))
U=P['U']
PIN=['c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b',
     'b7fae9d7d189f62185d297da02c849f9f06a7886d0fc80ad8d9c1428af828bce']
HASH=lambda b: hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def trees(src):
    heads=['bool refute(State','bool safe(State','int repair(State','bool try_repair(State','bool search(State']
    lines=[]
    for j,(left,right) in enumerate(zip(heads,heads[1:])):
        need(src.count(left)==1 and src.count(right)==1,'method signature')
        body=src[src.index(left):src.index(right)].strip()
        lines.append(body[:body.index('{')].strip())
        table=P['flatten'](P['parse'](body[body.index('{'):]))
        lines.extend(str(j)+'.'+' '.join(v) for v in table)
    return lines

ATOMS={'m':'(m i)','value':'(v i)','c.m':'(fst c i)','c.bad':'(snd c i)',
       'input.k':'(X.K s i)','input.v':'(E.Stored s i)','dest.k':'(X.K d i)',
       'dest.v':'(E.Stored d i)','keep':'(k i)','g':'(bit g i)','bad':'(b i)',
       'test':'(k i)','b':'(bit t i)','val':'(v i)'}
def word(e):
    """Closed syntax of the bit operands, with ordinary bitwise precedence."""
    if e in ATOMS:return ATOMS[e]
    if e.startswith('flip?'):
        yes,no=e[5:].split(':')
        return '(if flip then '+word(yes)[1:-1]+' else '+word(no)[1:-1]+')'
    for op,name in [('|','orb'),('^','xorb'),('&','andb')]:
        depth=0
        for i in range(len(e)-1,-1,-1):
            depth+=(e[i]==')')-(e[i]=='(')
            if depth==0 and e[i]==op:
                return '('+name+' '+word(e[:i])+' '+word(e[i+1:])+')'
    if e.startswith('~'):return '(negb '+word(e[1:])+')'
    if e.startswith('(') and e.endswith(')'):return word(e[1:-1])
    raise ValueError(e)
# Parser address, name of the local effect, type and surrounding C++ shell.
OPS=[
 ('1.0.0','overlap','(c:W.Packed) (m:E.Word)','!(',')'),
 ('1.0.1','overwrite','(v:E.Word) (c:W.Packed) (m:E.Word)','!flip&&(',')'),
 ('1.0.2','test','(c:W.Packed) (m:E.Word) (flip:bool)','Btest=',''),
 ('1.0.3','bad','(c:W.Packed) (m:E.Word) (flip:bool)','Bbad=',''),
 ('1.0.4','clash','(s:E.State) (b k:E.Word)','',''),
 ('2.2','block','(d:E.State) (k:E.Word)','Bblock=',''),
 ('2.4','toggle','(s d:E.State) (k:E.Word)','Btoggle=',''),
 ('2.9.1','occupied','(s d:E.State) (k:E.Word) (g:nat)','',''),
 ('2.9.2.3','protect','(k:E.Word) (g:nat)','!repair(a,b,',',target,readings-1)'),
 ('3.5','other','(t:nat) (v:E.Word)','!extend(src,b,',',true)')]
def compile_nodes(lines,policy):
    indexed={s.split(' ',2)[0]:s.split(' ',2)[2] for s in lines if s[0].isdigit()}
    need(len(indexed)==82,'statement addresses')
    need(policy=='vote[1][i]>=vote[0][i]?bit(i):0','preference')
    source={}
    compiled=[]
    for site,name,args,prefix,suffix in OPS:
        expr=indexed[site]
        need(expr.startswith(prefix) and expr.endswith(suffix),site)
        expression=expr[len(prefix):len(expr)-len(suffix)]
        source[site]=expression
        if name=='other':
            compiled.append('Definition preferred (up down t:nat) : E.Word :=\n  if Nat.leb down up then bit t else zero.')
        compiled.append('Definition '+name+' '+args+' : E.Word :=\n  fun i => '+word(expression)[1:-1]+'.')
    return '\n'.join(compiled)+'\n',source
def check(lines,native):
    expected=(HERE/'grammar.txt').read_text().splitlines()
    if native:
        expected=[x.replace('1.0 for autoc:f','1.0 for constauto&c:f') for x in expected]
    need(lines==expected,'unrecognized method tree')
def run(root,out):
    proof=(HERE/'Repair.v').read_text()
    canonical=proof.split('(* BEGIN repair expressions *)\n')[1].split('(* END repair expressions *)')[0]
    summary={}
    for i,(name,src) in enumerate([('Unified',(root/U).read_text()),('MatchedNative',P['matched'](root))]):
        need(HASH(src.encode())==PIN[i],name)
        t=trees(src)
        check(t,i)
        policy,=re.findall(r'B preferred\(int i\) const \{ return (.*?); \}',src)
        generated,exprs=compile_nodes(t,re.sub(r'\s+','',policy))
        need(canonical==generated,'bit operand translation')
        count=0
        for j,item in enumerate(t):
            if not item[0].isdigit():continue
            alt=t.copy()
            alt[j]=item+'changed'
            try: check(alt,i)
            except ValueError: count+=1
        need(count==82,'tree mutation')
        (out/(name+'.json')).write_text(json.dumps({'nodes':t,'expressions':exprs},indent=2)+'\n')
        (out/'generated.txt').write_text(generated)
        summary[name]=dict(sha256=HASH(src.encode()),methods=4,tree_nodes=count,changes_detected=count,
          compiled_operands=len(exprs)+1,operand_hash=HASH(generated.encode()))
    return summary
