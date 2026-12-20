"""Compile the public wrappers with CPython 3.12 and decode the normal decline regions."""
import ast, dis, hashlib, json, sys, types
from pathlib import Path
BASE=Path(__file__).resolve().parent
U='solvers/scc/unified_scc.py'
N='solvers/scc/native_scc.py'
V='solvers/scc/_scc_common.py'
L='benchmarks/unified/locklab.py'
PINS={U:'4d01d842dac1f1387439bdce3b00ebefd02dbddf0afc4aa011194c4171c8e51a',
      N:'22a4cf02fdc747bb09dd24545d24d927032d4429dc7bad5cbe1ffb88cbaf7d09',
      V:'c0ac241b8ffe5507880ecb3fe7ec17f113518accd3d88d199d4841940f699fbb',
      L:'cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a'}
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(data): return hashlib.sha256(data).hexdigest()
def nested(parent,name):
    r,=[i for i in parent.co_consts if isinstance(i,types.CodeType) and i.co_name==name]
    return r
def code(source,filename,cls):
    return nested(nested(compile(source,filename,'exec',dont_inherit=True,optimize=0),cls),'solve')
def decode(c):
    ins=list(dis.get_instructions(c,adaptive=False))
    need(not c.co_exceptiontable,'unexpected exception handlers')
    cut=next(i for i,x in enumerate(ins) if x.opname=='RETURN_VALUE')
    region=ins[:cut+1]
    addr={x.offset:j for j,x in enumerate(ins)}
    depth=0; targets={}; decoded=[]; records=[]
    for j,x in enumerate(region):
        a=x.argval; op=x.opname; z=x.arg
        if x.offset in targets: need(depth==targets[x.offset],'inconsistent stack join')
        need(x.offset%2==0 and c.co_code[x.offset]==x.opcode and
             c.co_code[x.offset+1]==(z or 0),'bad instruction word')
        nxt=ins[j+1].offset
        need(c.co_code[x.offset+2:nxt]==b'\0'*(nxt-x.offset-2),'uncounted inline cache')
        if op=='RESUME' and z==0: word='Resume'; delta=0
        elif op in ('LOAD_FAST','STORE_FAST'):
            need(c.co_varnames[z]==a,'local')
            word=('Read ' if op=='LOAD_FAST' else 'Save ')+{
              'self':'SelfVar','n':'CountVar','rows':'RowsVar','trace':'TraceVar',
              'answer':'AnswerVar','start':'TimerVar'}[a]
            delta=1 if op=='LOAD_FAST' else -1
        elif op=='LOAD_ATTR':
            need(c.co_names[z//2]==a and z%2==int(a in ('solve_certified','solve')),'method bit')
            word='Field '+{'_checker':'ToChecker','_original':'ToOriginal','_rewrite':'ToRewrite',
                           'solve':'ToSolve','solve_certified':'ToCertified'}[a]
            delta=z%2
        elif op=='STORE_ATTR' and a=='_original' and c.co_names[z]==a: word='WriteOriginal'; delta=-2
        elif op=='LOAD_GLOBAL':
            need(z%2==1 and c.co_names[z//2]==a,'missing NULL')
            word='Global '+{'perf_counter_ns':'Clock','_original_native':'NewNative',
                            '_original_unified':'NewUnified','validate_fallback':'Verify'}[a]
            delta=2
        elif op=='LOAD_CONST' and type(a)==int and a in (128,256):
            need(c.co_consts[z]==a,'constant'); word='Constant '+str(a); delta=1
        elif op=='KW_NAMES' and c.co_consts[z]==('trace',): word='TraceKeyword'; delta=0
        elif op=='POP_JUMP_IF_NOT_NONE':
            need(a==x.offset+2+2*z and j<addr[a]<=cut+1,'unknown exit')
            need(dis.stack_effect(x.opcode,z,jump=True)==-1,'jump effect')
            targets[a]=depth-1
            word='IfPresent '+str(addr[a]-j-1); delta=-1
        elif op=='CALL' and z in (0,1,2,3): word='Call '+str(z); delta=-z-1
        elif op=='POP_TOP': word='Drop'; delta=-1
        elif op=='RETURN_VALUE': word='Return'; delta=-1
        else: raise ValueError(op)
        need(dis.stack_effect(x.opcode,z,jump=False)==delta,'stack delta')
        before=depth; depth+=delta
        need(0<=depth<=c.co_stacksize,'stack bounds')
        decoded.append(word)
        records.append(dict(offset=x.offset,op=op,arg=z,meaning=x.argrepr,word=word,
                            before=before,after=depth,caches=(nxt-x.offset)//2-1))
    need(depth==0 and len(targets)==2 and ins[cut+1].offset in targets,'unexpected exit')
    return decoded,records

def render(words):
    return '['+';\n   '.join('; '.join(words[i:i+4]) for i in range(0,len(words),4))+'].'
def run(root,out):
    need(sys.version_info[:2]==(3,12) and sys.implementation.name=='cpython','use CPython 3.12')
    files={k:(root/k).read_bytes() for k in PINS}
    for k,v in files.items(): need(sha(v)==PINS[k],k)
    # Check the two primitive conditions whose numeric bounds enter the model.
    def has_test(tree,test):
        return any(isinstance(t,ast.If) and ast.dump(t.test)==ast.dump(ast.parse(test,mode='eval').body)
                   for t in ast.walk(tree))
    vf,=[i for i in ast.parse(files[V]).body if isinstance(i,ast.FunctionDef) and i.name=='validate_fallback']
    need(has_test(vf,'not 1 <= n <= limit or len(rows) > 100000') and
         isinstance(vf.body[-1].body[0],ast.Raise) and not vf.body[-1].orelse,'bounds')
    need(b'lib = self.libs[n > 64]' in files[L],'width selection')
    info={}; program=[]
    for k,cls,d in [(U,'UnifiedSCC','unifiedBytecode'),(N,'NativeSCC','nativeBytecode')]:
        c=code(files[k],k,cls)
        ops,records=decode(c)
        program.append('Definition '+d+' : list Op :=\n  '+render(ops))
        trials=[('self._checker.solve_certified(n, rows)','self._checker.solve_certified(rows, n)'),
                ('self._original.solve(n, rows','self._original.solve(rows, n'),
                ('if answer is None:', 'if answer is not None:'),
                ('if self._original is None:', 'if self._original is not None:'),
                ('validate_fallback(n, rows,','validate_fallback(rows, n,'),
                ('return self._original.solve(n, rows','return self._original.solve(n, ()'),
                ('self._checker.solve_certified(n, rows)','self._checker.solve_certified(n, ())')]
        if k==U: trials+=[('trace=trace)','trace=False)'),('validate_fallback(n, rows, 128)','validate_fallback(n, rows, 256)')]
        else: trials+=[('_original_native(self._rewrite)','_original_native(False)'),('validate_fallback(n, rows, 256)','validate_fallback(n, rows, 128)')]
        mutations=[]
        for old,new in trials:
            s=files[k].decode()
            need(old in s,old)
            try: changed=decode(code(s.replace(old,new,1),k,cls))[0]
            except (KeyError,ValueError,IndexError,StopIteration): change='rejected'
            else:
                need(ops!=changed,old); change='changed'
            mutations.append([old,new,change])
        (out/(cls+'.json')).write_text(json.dumps(dict(code=c.co_code.hex(),decoded=records,mutations=mutations),indent=2)+'\n')
        info[cls]=dict(opcodes=len(ops),cache_words=sum(x['caches'] for x in records),
                       return_offset=records[-1]['offset'],code_sha256=sha(c.co_code),controls=len(mutations))
    content=(BASE/'Python.template').read_text().replace('@CODE@','\n'.join(program))
    (out/'bytecode.txt').write_text('\n'.join(program)+'\n')
    need((BASE/'Python.v').read_text()==content,'bytecode translation mismatch')
    return dict(prefixes=info,proof_sha256=sha(content.encode()),pins=PINS)
