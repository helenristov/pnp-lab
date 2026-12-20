"""Live, read-only observation of the Python/ctypes boundary on a fixed fallback."""
import ctypes as ct
import dis, sys, subprocess, hashlib, json, types
from pathlib import Path
PINS={'benchmarks/unified/locklab.cpp': 'c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b',
 'benchmarks/unified/locklab.py': 'cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a',
 'solvers/engine/adapter.py': 'ffccd0ab83b8dc9e653d13ee6da65cef215863ec6ace031da852ff19056446d0',
 'solvers/engine/legacy/pairpass.py': '1537599a167a4612318398861731d9fd32d6244db61407c93154781ada59e6aa',
 'solvers/engine/solver/locklab.cpp': 'ff9b3f60cbe86560585db3106ab73d7d9c1a2f68381db75e3d23cfa4ec607325',
 'solvers/engine/solver/locklab.py': '237e4d2f491c6e9ba2b808359a92a27998d3356e3894ce4f8db47716a1158861',
 'solvers/engine/variants.py': 'c103345f703fc6ebc8e45b0dc61e3b5e345ea47eadb6574aef22a9202ddfaf86',
 'solvers/fast.py': '9dc87ec43b6cc7abcb5f4ec9c6a7974035c63b437d3cf349042e844448a511e1',
 'solvers/pack.cpp': 'e728048c8df34d9166ddbdbb66028800a470fd3a190fc950c3cc13df3e4ee4dc',
 'solvers/scc/_backend.py': '3f72a5437fe9123db30f81c369d9abc7bb2958b4be56d50ff6ce2d810d6e5ea3',
 'solvers/scc/_binary_coverage.py': 'd861aec28f9b39be230744cfede0cdcdc5833594bdc1a104c46c982082a4e68c',
 'solvers/scc/build_backend.py': '929fe7eceecfb7937db3d1499319cfee4201d9ce21e9c8800a20a91b093306c1',
 'solvers/scc/certfast.cpp': '6f230e13f39ab92a7ddb7f668da2b16b9aa3ff5e0e3a34b4eb14a34d2dd29f7b',
 'solvers/scc/native_scc.py': '22a4cf02fdc747bb09dd24545d24d927032d4429dc7bad5cbe1ffb88cbaf7d09',
 'solvers/scc/unified_scc.py': '4d01d842dac1f1387439bdce3b00ebefd02dbddf0afc4aa011194c4171c8e51a'}
CODES={'benchmarks/unified/locklab.py': ['Solver.solve', '4dbc423bb2db3e5cfeaf0778f864bb03e47890932b6ceb478e0eb7c37e64afe2'],
 'solvers/engine/adapter.py': ['Adapter.solve', '662231a566a5acdeddb5ee3714cecefb164fdd4f7fdff16e550e0cde0449a2b6'],
 'solvers/engine/solver/locklab.py': ['Solver.solve',
                                      '447f8018698f94e70fe5747cb0eaef409e4d4700009c0b276a295f3eddf1bfb4'],
 'solvers/fast.py': ['Fast.solve', '4592172f49a31d3605c9a10529bb13a6b3d7874b3ff98ab9d1a28b34748291c9'],
 'solvers/scc/_backend.py': ['Checker.solve_certified',
                             'be5409f891dd0d19b5f962927feed37a171dd6d727d5b9b2ee860cc61e59461a'],
 'solvers/scc/native_scc.py': ['NativeSCC.solve', 'd31974c7f082d9fbb1b2e6281b52dce744359210f0f2af6aeb8d9c978d74dbeb'],
 'solvers/scc/unified_scc.py': ['UnifiedSCC.solve', '26b1af37a00d289573d08ad85df845d5cd6ff78fa657cb220052813240dd744d']}

U='benchmarks/unified/locklab.py'
N='solvers/engine/solver/locklab.py'
FAST='solvers/fast.py'
ADAPT='solvers/engine/adapter.py'
CHECK='solvers/scc/_backend.py'
SAMPLE=((-1,),(-2,),(-3,),(1,2,3))
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(data): return hashlib.sha256(data).hexdigest()
def words(width):
    """Independently place one bit at a time in support and sign planes."""
    k=width//64
    data=[0]*(len(SAMPLE)*2*k)
    for i,row in enumerate(SAMPLE):
        for literal in row:
            limb,b=divmod(abs(literal)-1,64)
            data[2*k*i+limb]|=1<<b
            if literal<0: data[2*k*i+k+limb]|=1<<b
    return data
def paths(c,warm):
    ins=list(dis.get_instructions(c,adaptive=False))
    jumps=[x for x in ins if x.opname=='POP_JUMP_IF_NOT_NONE']
    need(len(jumps)==2 and ins[0].opname=='RESUME','branch inventory')
    offsets=[]
    for x in ins[1:]:
        if warm and jumps[1].offset<x.offset<jumps[1].argval:continue
        offsets.append(x.offset)
        if x.opname=='RETURN_VALUE':break
    need(offsets[-1]+2==jumps[0].argval,'nondecline edge')
    return offsets
def call_sites(c):
    ins=list(dis.get_instructions(c,adaptive=False))
    j,=[i for i,x in enumerate(ins) if x.opname=='STORE_FAST' and x.argval=='res']
    need(ins[j-1].opname=='CALL' and ins[j-1].arg==7,'FFI signature')
    need(any(x.opname=='LOAD_ATTR' and x.argval=='locklab' for x in ins[max(j-30,0):j]),'target')
    need(ins[j+1].opname=='LOAD_FAST' and ins[j+1].argval=='res','res readback')
    return ins[j-1].offset,ins[j].offset,ins[j+1].offset
def rows_ok(f): return tuple(map(tuple,f))==SAMPLE
def valid_return(x):
    need(type(x)==dict and x['status']=='UNSAT' and x['key'] is None and 'two_sat' not in x,'public answer')
def observe(solver,route,n,width,trace,warm,frames,backend):
    raw=words(width)
    rows=list(SAMPLE)
    pub=solver.solve.__code__
    offsets=[]
    timeline=[]
    original=solver._original
    boundary=U if route.startswith('Unified') else (N if route=='NativeAdapter' else FAST)
    fallback=ADAPT if route=='NativeAdapter' else boundary
    need((original is not None)==warm and solver.backend==backend,'config')
    kwargs={'trace':trace} if route.startswith('Unified') else {}
    evidence={}; refs={}; calls=[]
    def start(fr,event,v):
        if event!='call': return
        c=fr.f_code
        pair=frames.get(c.co_filename)
        if pair is None: return
        path,expected=pair
        if expected[0]!=c.co_qualname: return
        need(sha(c.co_code)==expected[1],path+' loaded bytecode')
        local=fr.f_locals
        need(local['n']==n and type(local['n']) is int,'n')
        if c is pub:
            tag='public'
            need(local['rows'] is rows and fr.f_lasti==0,'public args')
        elif path==CHECK:
            tag='checker'
            need(local['rows'] is rows and local['self'] is solver._checker,'checker args')
        elif path in (ADAPT,U,N,FAST):
            tag=path
            need(rows_ok(local['f']),'engine input')
            if path==fallback:
                need(local['f'] is rows and solver._original is local['self'],'fallback identity')
                need(original is None or local['self'] is original,'cached identity')
            if path==N: need(local['f'] is fr.f_back.f_locals['g'],'rewritten rows')
            if path in (N,U): need(local['mode']=='unified' and local['trace']==trace,'mode')
            if path==ADAPT: need(local['rewrite'] is True,'adapter flag')
        else: raise RuntimeError('unexpected monitored call')
        timeline.append('enter '+tag)
        fr.f_trace_lines=False
        fr.f_trace_opcodes=(tag in ('public',boundary))
        sites=call_sites(c) if tag==boundary else None
        def step(f,d,arg):
            if d=='opcode':
                loc=f.f_lasti
                if tag=='public':
                    offsets.append(loc)
                elif sites is not None and loc in sites:
                    calls.append(loc)
                    vals=f.f_locals
                    data=vals['data']; report=vals['report']
                    lib=vals['self'].engine.lib if path==FAST else vals['lib']
                    need(ct.sizeof(ct.c_uint64)==8 and data._type_ is ct.c_uint64,'uint64 data')
                    need(report._type_ is ct.c_uint64 and len(f.f_locals['f'])==4,'buffer shapes')
                    expected_args=[ct.c_int]*3+[ct.POINTER(ct.c_uint64)]*2+[ct.POINTER(ct.c_char),ct.c_int]
                    need(lib.locklab.argtypes==expected_args and lib.locklab.restype is ct.c_int,'ctypes signature')
                    if path==U: need(lib is vals['self'].libs[n>64],'Unified selected build')
                    modes=f.f_globals['locklab'].MODES if path==FAST else f.f_globals['MODES']
                    need(modes.index('unified')==4,'combined mode')
                    need(vals['n']==n and rows_ok(vals['f']),'loader n and f')
                    need(list(data)==raw and ct.sizeof(data)==8*len(raw),'loaded words')
                    if loc==sites[0]:
                        need('res' not in vals,'unexpected previous status')
                        refs.update(data=data,report=report,lib=lib)
                        evidence.update(row_count=len(vals['f']),before=list(data),word_bytes=8,
                                        combined_mode=4,offsets=list(sites))
                        timeline.append('call locklab')
                    else:
                        need(data is refs['data'] and report is refs['report'] and lib is refs['lib'],'buffer alias')
                        if loc==sites[1]:
                            evidence['after']=list(data)
                            timeline.append('returned from locklab')
                        else:
                            need(type(vals['res']) is int and vals['res']==0,'C return')
                            evidence['res']=vals['res']
                            timeline.append('res assigned')
            elif d=='return':
                timeline.append('exit '+tag)
                if tag=='checker':
                    need(arg is None,'certifier made a decision')
                    if backend=='cpp':
                        need(f.f_locals['result'] is None,'extension did not decline directly')
                else:
                    valid_return(arg)
                    if tag==fallback: refs['answer']=arg
                    if tag=='public':
                        need(arg is refs['answer'] and f.f_locals['answer'] is None,'return identity')
            elif d=='exception':
                raise RuntimeError('unexpected exception in '+tag)
            return step
        return step
    need(sys.gettrace() is None,'fresh process required')
    # On 3.12 an existing frame must request opcode events when tracing is enabled.
    parent=sys._getframe()
    previous=parent.f_trace_opcodes
    try:
        parent.f_trace_opcodes=True
        sys.settrace(start)
        answer=solver.solve(n,rows,**kwargs)
    finally:
        sys.settrace(None)
        parent.f_trace_opcodes=previous
        del parent
    valid_return(answer)
    need(rows_ok(rows),'input mutated')
    need(offsets==paths(pub,warm),('offsets',route,warm,offsets,paths(pub,warm)))
    need(calls==evidence['offsets'],'single C invocation')
    nested=['enter '+N] if fallback==ADAPT else []
    exited=['exit '+N] if fallback==ADAPT else []
    expected=['enter public','enter checker','exit checker','enter '+fallback]+nested+[
              'call locklab','returned from locklab','res assigned']+exited+['exit '+fallback,'exit public']
    need(timeline==expected,('event order',timeline))
    need(('trace' in answer)==trace,'trace flag')
    return dict(build=route,declared=n,width=width,backend=backend,warm=warm,
                solver_trace=trace,rows=rows,public_offsets=offsets,events=timeline,
                ffi=evidence,status=answer['status'],declined=True)
def run(root,out):
    need(sys.version_info[:2]==(3,12) and sys.implementation.name=='cpython','CPython 3.12 required')
    root=root.resolve()
    for name,digest in PINS.items():
        need(sha((root/name).read_bytes())==digest,'source '+name)
    frames={str(root/p):(p,pin) for p,pin in CODES.items()}
    subprocess.run([sys.executable,'-IBS',str(root/'solvers/scc/build_backend.py')],cwd=root,
                   check=True,capture_output=True)
    sys.path.insert(0,str(root))
    observed=[]; controls=[]
    try:
        from solvers.scc import unified_scc,native_scc
        for backend in ('python','cpp'):
            for route,n,w in (('Unified64',3,64),('Unified128',65,128),
                              ('NativeFast',3,256),('NativeAdapter',3,256)):
                unified=route.startswith('Unified')
                for trace in ((False,True) if unified else (False,)):
                    obj=(unified_scc.UnifiedSCC(backend=backend) if unified else
                         native_scc.NativeSCC(rewrite=(route=='NativeAdapter'),backend=backend))
                    for warm in (False,True):
                        observed.append(observe(obj,route,n,w,trace,warm,frames,backend))
                    need(sys.gettrace() is None,'trace hook left installed')
                    answer=obj.solve(n,list(SAMPLE),**({'trace':trace} if unified else {}))
                    valid_return(answer)
                    need(('trace' in answer)==trace,'control trace')
                    controls.append(dict(build=route,declared=n,backend=backend,warm=True,
                                         solver_trace=trace,status=answer['status']))
    finally:
        sys.path.pop(0)
    need(len(observed)==24 and len(controls)==12,'coverage')
    saved=json.dumps(dict(traced=observed,untraced=controls),sort_keys=True,indent=2)+'\n'
    (out/'observations.json').write_text(saved)
    return dict(traced=len(observed),untraced=len(controls),checker_declines=len(observed),
                opcode_events=sum(len(r['public_offsets']) for r in observed),
                observed_rows=sum(r['ffi']['row_count'] for r in observed),
                words_each_snapshot=sum(len(r['ffi']['before']) for r in observed),
                observation_sha256=sha(saved.encode()),pins=PINS,loaded_code=CODES)
