"""Fallback negative-status projection for Paper 07. Targets the pinned source."""
from pathlib import Path
import os, ast, re, sys, hashlib, subprocess, json
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
def need(test,why):
    if not test:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
PINS={
    'benchmarks/unified/locklab.cpp':'c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b',
    'benchmarks/unified/locklab.py':'cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a',
    'solvers/fast.py':'9dc87ec43b6cc7abcb5f4ec9c6a7974035c63b437d3cf349042e844448a511e1',
    'solvers/pack.cpp':'e728048c8df34d9166ddbdbb66028800a470fd3a190fc950c3cc13df3e4ee4dc',
    'solvers/scc/unified_scc.py':'4d01d842dac1f1387439bdce3b00ebefd02dbddf0afc4aa011194c4171c8e51a',
    'solvers/scc/native_scc.py':'22a4cf02fdc747bb09dd24545d24d927032d4429dc7bad5cbe1ffb88cbaf7d09',
    'solvers/engine/adapter.py':'ffccd0ab83b8dc9e653d13ee6da65cef215863ec6ace031da852ff19056446d0',
    'solvers/engine/variants.py':'c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86',
    'solvers/engine/inputs.py':'39b7c06a7edebd650171eb93a8eb395192ca95e2231daae0be70f3c52c820b5f',
    'solvers/engine/bounds.py':'c4f75a386cfcddfcc12ca6e607a11f9f6a71c328c1f68153c08df6bdf910199c',
    'solvers/engine/solver/locklab.py':'237e4d2f491c6e9ba2b808359a92a27998d3356e3894ce4f8db47716a1158861',
    'solvers/engine/solver/locklab.cpp':'ff9b3f60cbe86560585db3106ab73d7d9c1a2f68381db75e3d23cfa4ec607325',
    'solvers/engine/solver/bits.hpp':'f0dc15ad4a78d5c57185ee50a3471b099f0f8fe0b3bd1d9030fcd3901f4d191b',
    'solvers/engine/legacy/pairpass.py':'1537599a167a4612318398861731d9fd32d6244db61407c93154781ada59e6aa',
}
def narrow(ir):
    sig='int locklab (int n, int mode, int size, const uint64_t * packed, uint64_t * result, char * trace, int capacity)\n{\n'
    need(ir.count(sig)==1,'wrapper signature')
    return sig+ir.split(sig)[1].split('\n}\n')[0]+'\n}\n'
def graph(src):
    lines=[l.strip().removesuffix(' [return slot optimization]') for l in src.splitlines() if l.strip() and not l.strip().startswith('//')]
    ret={m[1] for l in lines if (m:=re.fullmatch(r'return (D\.\d+);',l))}
    need(len(ret)==1,'return registers')
    rc,=ret
    refs=[l for l in lines if re.search(r'\b'+re.escape(rc)+r'\b',l)]
    copies=[m[1] for l in refs if (m:=re.fullmatch(re.escape(rc)+r' = (iftmp\.\d+);',l))]
    need(len(copies)==1,'result copy')
    tmp,=copies
    labels={}
    for i,l in enumerate(lines):
        if m:=re.fullmatch(r'<(D\.\d+)>:',l):
            need(m[1] not in labels,'label overlap')
            labels[m[1]]=i
    edges={};ops={}
    for i,l in enumerate(lines):
        edges[i]=[(i+1,())]
        if m:=re.fullmatch(r'if \((.+)\) goto <(D\.\d+)>; else goto <(D\.\d+)>;',l):
            cond=m[1]
            flag=(cond=='sat != 0')
            need(flag or not re.search(r'\b(sat|'+re.escape(rc)+'|'+re.escape(tmp)+r')\b',cond),'unexpected status condition')
            edges[i]=[(labels[m[2]],('Check true',) if flag else ()),
                      (labels[m[3]],('Check false',) if flag else ())]
        elif m:=re.fullmatch(r'goto <(D\.\d+)>;',l):
            edges[i]=[(labels[m[1]],())]
        elif l=='return '+rc+';':
            ops[i]='Finish';edges[i]=[]
        elif l=='sat = {anonymous}::Engine::solve (&e);':ops[i]='Invoke'
        elif l==tmp+' = 1;':ops[i]='SetTemp COne'
        elif l==tmp+' = 0;':ops[i]='SetTemp CZero'
        elif l==rc+' = -1;':ops[i]='SetError'
        elif l==rc+' = '+tmp+';':ops[i]='Move'
        elif l=='__builtin_unreachable ();':edges[i]=[]
        elif l not in ('bool sat;','int '+rc+';','int '+tmp+';'):
            need(not re.search(r'\b(sat|'+re.escape(rc)+'|'+re.escape(tmp)+r'|goto|return|switch|if|asm|throw)\b',l),'unprojected status instruction '+l)
    need(list(ops.values()).count('Invoke')==1 and list(ops.values()).count('Finish')==5,'unexpected exits')
    need(lines.count('catch (NULL)')==1,'handler')
    catch=lines.index('catch (NULL)')
    need([e for i,e in ops.items() if i>=catch]==['SetError','Finish'],'exception')
    need(all(len(edges[i])==1 and edges[i][0][0]==i+1 for i in range(catch,next(i for i,e in ops.items() if i>catch and e=='Finish'))),'handler flow')


    # Number every nonblank noncomment dump line. Keep silent fall-through
    # steps, including declarations and braces. A normal final trap may
    # never fall through to the closing brace. Model a final sink.
    retained=range(len(lines))
    need(lines[-1]=='}' and lines[-2]=='__builtin_unreachable ();','end trap')
    edges[len(lines)-1]=[]
    arcs=[];exits=[]
    for n,i in enumerate(retained):
        if ops.get(i)=='Finish':
            exits.append(n);continue
        for j,mark in edges[i]:
            need(j in retained,"alien edge")
            need(not mark or i not in ops,'action collision')
            tag=ops.get(i,mark[0] if mark else 'Nop')
            arcs.append((n,tag,j))
    # Propose history candidates. The Coq verifier independently checks
    # all successor closures, entry histories and terminal coverage.
    histories=[set() for _ in retained]
    work=[(0,()),(catch,())]
    while work:
        i,hist=work.pop()
        need(len(hist)<20,'nonconverging certificate')
        if hist in histories[i]: continue
        histories[i].add(hist)
        for x,tag,y in arcs:
            if x==i:work.append((y,hist if tag=='Nop' else hist+(tag,)))
    return dict(arcs=arcs,exits=exits,handler=catch,histories=[sorted(h) for h in histories],
                table=[dict(pc=n,index=i,instruction=lines[i]) for n,i in enumerate(retained)])
def reachable(g,engine):
    # An independent register-level consistency control. Explore both possible
    # branches whenever an unrelated condition is omitted. Do not use histories.
    work=[(0,None,None,None),(g["handler"],None,None,None)]
    seen=set()
    outcomes=set()
    while work:
        state=work.pop()
        if state in seen:continue
        seen.add(state)
        i,b,tmp,rc=state
        if i in g["exits"]:
            outcomes.add((b,rc))
        for x,tag,j in g["arcs"]:
            if x!=i: continue
            sat,t,v=b,tmp,rc
            if tag=='Invoke':sat=engine
            elif tag.startswith('Check '):
                if (tag=='Check true')!=b or b is None:continue
            elif tag=='Move':v=t
            elif tag=='SetError':v=-1
            elif tag=='SetTemp COne':t=1
            elif tag=='SetTemp CZero':t=0
            else:need(tag=='Nop','control op')
            work.append((j,sat,t,v))
    need(outcomes=={(None,-1),(engine,-1),(engine,int(engine))},'status reachability')
    return {'states':len(seen),'outcomes':sorted(outcomes,key=repr)}

def compile_gimple(root,out):
    # Invoke the original builders, including Adapter's matched source generation.
    sys.path.insert(0,str(root))
    captures={}
    import tempfile
    try:
        from solvers.scc import native_scc,unified_scc
        for m in (native_scc,unified_scc):
            need(Path(m.__file__).resolve().is_relative_to(root),'wrong solver binding')
        original=subprocess.run
        with tempfile.TemporaryDirectory() as td:
            def hook(cmd,*args,**kwargs):
                files=[Path(x) for x in cmd if str(x).endswith('/locklab.cpp')]
                if files:
                    w=256 if '-march=native' in cmd else (128 if '-DWIDE' in cmd else 64)
                    need(len(files)==1 and '-O3' in cmd,'build')
                    path=Path(td)/f'{w}.gimple'
                    src=files[0].read_text()
                    if w==256:
                        need('-DIMPROVED=1' in cmd and 'int budget=4096;' in src and 'stats[DEAD]' in src,'matched')
                    r=original([*cmd,'-fdump-tree-gimple='+str(path)],*args,**kwargs)
                    dump=path.read_text()
                    sig='bool {anonymous}::Engine::solve (struct Engine * const this)'
                    need(dump.count(sig)==1,'unexpected solve signature')
                    body=sig+dump.split(sig)[1].split('\n}\n')[0]+'\n}\n'
                    target=out/('solve_'+str(w)+'.gimple')
                    need(not target.exists() or target.read_text()==body,'different solve dumps')
                    target.write_text(body)
                    item=(sha(src.encode()),narrow(dump))
                    need(captures.get(w,item)==item,'inconsistent duplicate build')
                    captures[w]=item
                    return r
                return original(cmd,*args,**kwargs)
            with patch.dict(os.environ,{'CXX':'g++'}),patch.object(subprocess,'run',hook):
                u=unified_scc._original_unified()
                u.libs[True]=u.compile(True)
                adapter=native_scc._original_native(True)
                fast=native_scc._original_native(False)
        return captures,(u,adapter,fast),unified_scc,native_scc
    finally:sys.path.pop(0)

def same(node,expected):
    need(ast.dump(node)==ast.dump(ast.parse(expected).body[0]),'statement '+ast.unparse(node))
def expr(node,expected):
    need(ast.dump(node)==ast.dump(ast.parse(expected,mode='eval').body),'expression '+ast.unparse(node))
def field(call):
    expr(call.func,'dict')
    need(not call.args,'positional data')
    keys=[k.value for k in call.keywords if k.arg=='status']
    need(len(keys)==1,'unique status')
    return keys[0]
def decoder(fn,short=False):
    # Full sources are pinned. Require the direct FFI call, a guard on
    # its actual return register, and the exact conditional used for status.
    body=fn.body
    pos=2 if short else len(body)-7
    need(len(body)==7 if short else len(body) in (11,12),'return path structure')
    if short:
        same(body[pos],"res=self.engine.lib.locklab(n,locklab.MODES.index('unified'),len(f),data,report,None,0)")
        same(body[4],"key=None")
        expr(body[5].test,'res')
        same(body[5].body[-1],'check_key(n,f,key)')
        call=body[-1].value
    else:
        same(body[pos],'res=lib.locklab(n,MODES.index(mode),len(f),data,report,buf,len(buf) if trace else 0)')
        expr(fn.args.defaults[0],"'unified'")
        expr(body[pos+2].value.test,'res==1')
        expr(body[pos+2].value.orelse,'None')
        same(body[pos+3],"if key is not None and not satisfies(f,key):raise RuntimeError('Rejected key')")
        need(ast.unparse(body[-3].targets[0])=='answer','binding')
        same(body[-2],"if trace: answer['trace']=buf.value.decode().splitlines()")
        same(body[-1],'return answer')
        call=body[-3].value
    guard=body[pos+1]
    expr(guard.test,'res not in (0,1)')
    need(len(guard.body)==1 and not guard.orelse and isinstance(guard.body[0],ast.Raise),'error handler')
    status=field(call)
    expr(status.test,'res')
    labels=[ast.literal_eval(x) for x in (status.orelse,status.body)]
    need(set(labels)=={'SAT','UNSAT'},'status strings')
    return [list(ast.literal_eval(guard.test.comparators[0])),labels[1],labels[0]]

def python_projection(root):
    summary={};syntax={};controls=0
    for name,path in {
        'Unified':'benchmarks/unified/locklab.py',
        'NativeFast':'solvers/fast.py',
        'NativeAdapter':'solvers/engine/solver/locklab.py',
        'Adapter':'solvers/engine/adapter.py',
        'Uentry':'solvers/scc/unified_scc.py',
        'Nentry':'solvers/scc/native_scc.py'}.items():
        module=ast.parse((root/path).read_text())
        fn,=[x for x in ast.walk(module) if isinstance(x,ast.FunctionDef) and x.name=='solve']
        body=fn.body
        summary[name]={'file':path,'lines':[fn.lineno,fn.end_lineno],'statements':len(body)}
        if name in ('Uentry','Nentry'):
            guard=body[1 if name=='Uentry' else 2]
            expr(guard.test,'answer is None')
            same(guard.body[-1],'return self._original.solve(n,rows'+(',trace=trace)' if name=='Uentry' else ')'))
        elif name=='Adapter':
            need(len(body)==8,'adapter size')
            same(body[1],'g,rep=bounds.rewrite(n,f) if rewrite else (f,None)')
            same(body[3],'r=self.engine.solve(n,g)')
            same(body[4],"if rewrite and r['status']=='SAT':r['key']=bounds.expand(n,r['key'],rep)")
            same(body[5],"if r['status']=='SAT':check_key(n,f,r['key'])")
            expr(field(body[-1].value),"r['status']")
            expr(fn.args.defaults[0],'True')
        else:
            short=name=='NativeFast'
            if not short:
                need(any(ast.unparse(x)=='lib.locklab.restype = ct.c_int' for x in ast.walk(module) if isinstance(x,ast.Assign)),'ABI return')
            syntax[name]=decoder(fn,short)
            # Mutations occur in temporary parsed trees only.
            import copy
            mutant=copy.deepcopy(fn)
            key=field(mutant.body[-1 if short else -3].value)
            key.body,key.orelse=key.orelse,key.body
            need(decoder(mutant,short)!=syntax[name],'missed status mutation');controls+=1
            mutant=copy.deepcopy(fn)
            mutant.body[3 if short else -6].test=ast.parse('res not in (-1,0,1)',mode='eval').body
            try:decoder(mutant,short)
            except ValueError:controls+=1
            else:raise ValueError('missed error mutation')
    return syntax,summary,controls

def expr_list(rows,sep='; '):
    return '['+sep.join(rows)+']'

OP={'Nop':'Silent','Check true':'(Branch true)','Check false':'(Branch false)',
    'SetTemp COne':'(Write 1)','SetTemp CZero':'(Write 0)','Invoke':'Call','Move':'Copy','SetError':'Error'}

def compile_cfg(g,suffix):
    out=[]
    arcs=[f'Edge L{i} {OP[k]} L{j}' for i,k,j in g['arcs']]
    data=expr_list(['; '.join(arcs[i:i+4]) for i in range(0,len(arcs),4)],';\n   ')
    out.append(f'Definition graph{suffix} := Program L0 L{g["handler"]}\n  '+data+'\n  '+expr_list('L'+str(x) for x in g['exits'])+'.')
    def term(t):return 'A.'+t.replace(' C',' A.C')
    def hist(h):return expr_list(term(t) for t in h)
    bag=lambda group:expr_list(hist(h) for h in group)
    # Reuse equal history bags in the certificate.
    bags=list(dict.fromkeys(bag(hs) for hs in g['histories']))
    ids=[f'bag{suffix}{i}' for i in range(len(bags))]
    out.extend(f'Definition {ident} : list A.Trace := {b}.' for ident,b in zip(ids,bags))
    items=[ids[bags.index(bag(hs))] for hs in g['histories']]

    cases=[' | '+' | '.join('L'+str(i) for i,y in enumerate(items) if y==x)+' => '+x for x in ids if x!=ids[0]]
    out.append(f'Definition cert{suffix} : Certificate := fun i => match i with\n'+'\n'.join(cases)+'\n | _ => '+ids[0]+' end.')
    return '\n'.join(out)

def program(graphs,syntax):
    u=graphs[64]
    need(graphs[128]!=u,'expected distinct addresses')
    out=[compile_cfg(u,'U'),compile_cfg(graphs[128],'W'),compile_cfg(graphs[256],'N')]
    for op,value in [('code','graph'),('certificate','cert')]:
        out.append(f'Definition {op} (w:A.Build) := match w with\n  | A.Unified64 => {value}U | A.Unified128 => {value}W\n  | A.NativeFast | A.NativeAdapter => {value}N end.')
    out.append('Definition decoder (w:A.Build) := match w with')
    for name,k in [('Unified64','Unified'),('Unified128','Unified'),('NativeFast','NativeFast'),('NativeAdapter','NativeAdapter')]:
        choices,yes,no=syntax[k]
        out.append(f'  | A.{name} => Decode {expr_list(map(str,choices))} A.{yes} A.{no}')
    out.append('  end.')
    locs=['L'+str(i) for i in range(max(len(g['histories']) for g in graphs.values()))]
    pc='Inductive PC :=\n  '+' |\n  '.join(' | '.join(locs[j:j+10]) for j in range(0,len(locs),10))+'.'
    return (HERE/'Api.template').read_text().replace('@PC@',pc).replace('@GENERATED@','\n'.join(out))

def run(root,out):
    root,out=Path(root).resolve(),Path(out).resolve()
    out.mkdir(exist_ok=True,parents=True)
    for name,digest in PINS.items():
        need(sha((root/name).read_bytes())==digest,'changed '+name)
    syntax,summary,ast_controls=python_projection(root)
    captures,builds,u,n=compile_gimple(root,out)
    need(set(captures)=={64,128,256},'missing build')
    graphs={};controls=0;cpp={}
    for w,(digest,src) in captures.items():
        (out/f'wrapper_{w}.gimple').write_text(src)
        g=graphs[w]=graph(src)
        g["reachable"]=[reachable(g,b) for b in (False,True)]
        tmp,=re.findall(r'  D\.\d+ = (iftmp\.\d+);',src)
        for mutant in (src.replace(tmp+' = 1;',tmp+' = 0;'),
                       src.replace('sat != 0','sat == 0')):
            try:changed=graph(mutant)['arcs']!=g['arcs']
            except ValueError:changed=True
            need(changed,'undetected compiler-projection mutation')
            controls+=1
        cpp[str(w)]={'cpp_sha256':digest,'vertices':len(g['table']),'arcs':len(g['arcs']),
                     'backs':sum(i>=j for i,tag,j in g['arcs']),'return_sites':len(g['exits']),
                     'live_histories':sum(map(len,g['histories']))}
    generated=program(graphs,syntax)
    need((HERE/'Api.v').read_text()==generated,'generated Coq source changed')
    for p,v in [('projection',summary),('graphs',graphs),('decoder',syntax)]:
        (out/(p+'.json')).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
    return {'builds':cpp,'decoder_mutations':ast_controls,'gimple_mutations':controls,
            'pinned_files':len(PINS),'proof_sha256':sha(generated.encode())}

if __name__=='__main__':print(run(Path(sys.argv[1]),Path(sys.argv[2])))
