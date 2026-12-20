"""Replay the negative fallback panel of Paper 07. Requires the original review ZIP."""
import csv,ctypes as ct,hashlib,json,sys,subprocess,runpy,types
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
ARCHIVE='b5bd019a14c707b60006a9abd26ed62b6595d311165e3d9fdadc59c0ac06ea33'
SOLVER='d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0'
def need(cond,msg):
    if not cond:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def frozen(rows):return tuple(map(tuple,rows))
def valid(n,rows):
    need(1<=n<=256 and len(rows)<=100000,'range')
    for c in rows:
        need(0<=len(c)<=3 and len(set(map(abs,c)))==len(c),'invalid row')
        need(all(type(i) is int and 1<=abs(i)<=n for i in c),'invalid literal')
def project(n,f,rep,g):
    # Validate the supplied rewrite using the binary consequences in the original
    # rows. No witness is constructed for the C++ solve relation here.
    pairs={frozenset(r) for r in f if len(r)==2}
    triples={frozenset(r) for r in f if len(r)==3}
    for c in triples:
        for x in c:
            p=c-{x}
            if p|{-x} in triples:pairs.add(p)
    graph={i:set() for i in range(1,n+1)}
    for pair in pairs:
        a,b=tuple(pair)
        if frozenset((-a,-b)) in pairs:
            graph[abs(a)].add((abs(b),int((a>0)==(b>0))))
            graph[abs(b)].add((abs(a),int((a>0)==(b>0))))
    # Closed components contribute fixed signs relative to their least member.
    labels={}; conflict=False
    for i in graph:
        if i in labels:continue
        labels[i]=i; queue=[i]
        for x in queue:
            for y,op in graph[x]:
                value=-labels[x] if op else labels[x]
                if y in labels:
                    if labels[y]!=value:conflict=True
                else:labels[y]=value; queue.append(y)
    if conflict:
        need(rep is None and frozen(g)==((),),'conflicting rewrite')
        return 'conflict'
    need(rep==labels,'wrong representative')
    def emit(row):
        s=[]
        for x in row:
            v=labels[abs(x)]*(1 if x>0 else -1)
            if -v in s:return None
            if v not in s:s.append(v)
        return tuple(s)
    expected=tuple(p for c in f if (p:=emit(c)) is not None)
    need(frozen(g)==expected,'wrong rewrite')
    return 'changed' if expected!=f else 'identity'

def expected_bytes(width,g):
    # Integer formula for each plane, then lowest limb first as bytes.
    return b''.join(sum(1<<(abs(x)-1) for x in c if (not sign or x<0)).to_bytes(width//8,'little')
                    for c in g for sign in (False,True))

def observe(solver,n,rows,name,backend,frames,o,trace=False):
    adapter=name.endswith('+rewrite');unified=name.startswith('Unified')
    width=(128 if n>64 else 64) if unified else 256
    route='Unified'+str(width) if unified else ('NativeAdapter' if adapter else 'NativeFast')
    boundary=o.U if unified else (o.N if adapter else o.FAST)
    fallback=o.ADAPT if adapter else boundary
    f=frozen(rows);valid(n,f)
    need(n<=width and any(len(c)==3 for c in f),'decline precondition')
    pub=solver.solve.__code__;prior=solver._original
    warm=prior is not None; events=[];opcodes=[]; ffi=[]; seen={};info={}
    need(solver.backend==backend and (not adapter or solver._rewrite is True),'route')
    def enter(frame,event,arg):
        if event!='call':return
        code=frame.f_code
        pair=frames.get(code.co_filename)
        if not pair or pair[1][0]!=code.co_qualname:return
        path,data=pair; need(sha(code.co_code)==data[1],path)
        v=frame.f_locals
        need(v['n']==n and type(v['n']) is int,'input n')
        if code is pub:
            tag='public';need(v['rows'] is rows and v['self'] is solver,'entry')
        elif path==o.CHECK:
            tag='check';need(v['rows'] is rows and v['self'] is solver._checker,'check args')
        elif path==fallback or path==boundary:
            tag=path
            if path==fallback:
                need(v['f'] is rows and frozen(rows)==f,'input forwarded')
                need(solver._original is v['self'] and (not warm or prior is v['self']),'cache')
            if path==o.ADAPT:need(v['rewrite'] is True,'rewrite mode')
            if path==boundary:
                if adapter:
                    outer=frame.f_back.f_locals
                    need(outer['g'] is v['f'],'adapter forwarding')
                    info['rewrite']=project(n,f,outer['rep'],v['f'])
                else:info['rewrite']='none'
                if path in (o.U,o.N):
                    need(v['trace']==trace and v['mode']=='unified','search mode')
                g=frozen(v['f']);valid(n,g)
                seen['packed']=expected_bytes(width,g);seen['g']=g
                info['packed_rows']=len(g);info['sha256']=sha(seen['packed'])
        else:raise RuntimeError(path)
        events.append('+'+tag)
        frame.f_trace_lines=False;frame.f_trace_opcodes=tag in ('public',boundary)
        sites=o.call_sites(code) if tag==boundary else ()
        def step(fr,e,a):
            if e=='opcode':
                loc=fr.f_lasti
                if tag=='public':opcodes.append(loc)
                elif loc in sites:
                    ffi.append(loc);values=fr.f_locals;buf=values['data'];out=values['report']
                    lib=values['self'].engine.lib if path==o.FAST else values['lib']
                    need(buf._type_ is ct.c_uint64 and out._type_ is ct.c_uint64,'word type')
                    need(lib.locklab.argtypes==[ct.c_int]*3+[ct.POINTER(ct.c_uint64)]*2+
                         [ct.POINTER(ct.c_char),ct.c_int] and lib.locklab.restype is ct.c_int,'signature')
                    modes=fr.f_globals['locklab'].MODES if path==o.FAST else fr.f_globals['MODES']
                    need(modes.index('unified')==4 and values['n']==n,'mode and size')
                    if unified:need(lib is values['self'].libs[n>64],'build')
                    need(frozen(values['f'])==seen['g'] and bytes(buf)==seen['packed'],'row bytes')
                    if loc==sites[0]:
                        seen.update(buf=buf,out=out,lib=lib,sites=sites)
                        need('res' not in values,'early return')
                    else:need(seen['buf'] is buf and seen['out'] is out and seen['lib'] is lib,'references')
                    if loc==sites[2]:need(type(values['res']) is int and values['res']==0,'zero')
            elif e=='return':
                events.append('-'+tag)
                if tag=='check':
                    need(a is None,'decline')
                    if backend=='cpp':
                        ret=fr.f_locals['result'];need(ret is None or ret is NotImplemented,'cpp result')
                        info['checker']='delegated' if ret is NotImplemented else 'cpp'
                    else:info['checker']='python'
                else:
                    o.valid_return(a)
                    if tag==fallback:seen['result']=a
                    if tag=='public':need(a is seen['result'] and fr.f_locals['answer'] is None,'reply')
            elif e=='exception':raise RuntimeError('exception on '+tag)
            return step
        return step
    need(sys.gettrace() is None,'use fresh interpreter')
    parent=sys._getframe();saved=parent.f_trace_opcodes
    try:
        parent.f_trace_opcodes=True;sys.settrace(enter)
        answer=solver.solve(n,rows,**({'trace':trace} if unified else {}))
    finally:
        sys.settrace(None);parent.f_trace_opcodes=saved;del parent
    need(frozen(rows)==f and opcodes==o.paths(pub,warm),'opcode trace or input')
    expected=['+public','+check','-check','+'+fallback]+(['+'+boundary,'-'+boundary] if adapter else [])+['-'+fallback,'-public']
    need(events==expected and ffi==list(seen['sites']),'timeline')
    stats=answer.get('work',answer)
    info.update(build=route,backend=backend,n=n,m=len(rows),warm=warm,trace=trace,outer=type(rows).__name__,
                public_ops=len(opcodes),nodes=stats['nodes'],splits=stats['splits'],
                words=len(seen['packed'])//8,nonzero_high=any(abs(x)>64 for c in seen['g'] for x in c),
                res=0,status=answer['status'])
    return info

def main(package,out,tuple_control=False):
    need(sys.version_info[:2]==(3,12) and sys.implementation.name=='cpython' and sys.byteorder=='little','CPython 3.12 little endian')
    need(sha(package.read_bytes())==ARCHIVE,'review ZIP')
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        base=Path(tmp).resolve()
        with ZipFile(package) as z:z.extractall(base)
        kit=base/'LockLab07';src=kit/'LockLab-Repair-Verification-Source.zip'
        need(sha(src.read_bytes())==SOLVER,'solver SHA')
        root=base/'snapshot'
        with ZipFile(src) as z:z.extractall(root)
        def readfile(name):return list(csv.DictReader((kit/'checks'/name).read_text().splitlines()))
        primary=[x for x in readfile('observations.csv') if x['path']=='fallback' and x['actual']=='UNSAT']
        secondary=[x for x in readfile('branches.csv') if x['actual']=='UNSAT']
        need(len(primary)==226 and len(secondary)==48,'cohort')
        o=types.SimpleNamespace(**runpy.run_path(str(kit/'LockLab07Execution/observe/observe.py')))
        fixtures=types.SimpleNamespace(**runpy.run_path(str(kit/'checks/check.py')))
        for path,digest in o.PINS.items():need(sha((root/path).read_bytes())==digest,'source '+path)
        frames={str(root/p):(p,pin) for p,pin in o.CODES.items()}
        subprocess.run([sys.executable,'-IBS',str(root/'solvers/scc/build_backend.py')],check=True,cwd=root,capture_output=True)
        sys.path.insert(0,str(root))
        from solvers.scc.unified_scc import UnifiedSCC
        from solvers.scc.native_scc import NativeSCC
        sys.path[:0]=[str(root/'solvers/engine'),str(root/'solvers/engine/solver')]
        from bounds import make
        base_cases={(a,b):(n,f) for a,b,n,f in fixtures.panels(root)}
        records=[]
        for name in ['Unified-SCC','Native-SCC','Native-SCC+rewrite']:
            unified=name=='Unified-SCC'
            cases=base_cases|{(a,b):(n,f) for a,b,n,f in fixtures.boundary(128 if unified else 256)}
            for backend in ('python','cpp'):
                solver=UnifiedSCC(backend=backend) if unified else NativeSCC(rewrite=name.endswith('+rewrite'),backend=backend)
                for entry in primary+secondary:
                    if (entry['solver'],entry['backend'])!=(name,backend):continue
                    if 'panel' in entry:
                        panel,tag=entry['panel'],entry['id']
                        n,f=cases[panel,tag]
                    else:
                        panel='supplement';tag=entry['groups']+'-'+entry['connected']
                        need(entry['drop_first']=='0','supplement')
                        n,f=make(int(entry['groups']),bool(int(entry['connected'])))
                    need(int(entry['n'])==n and int(entry['m'])==len(f) and entry['expected']=='UNSAT','fixture')
                    if tuple_control: f=tuple(f)
                    result=observe(solver,n,f,name,backend,frames,o,trace=tuple_control and unified)
                    need(all(result[k]==int(entry[k]) for k in ('nodes','splits')),'work counts')
                    records.append(dict(panel=panel,id=tag,**result))
                print(name,backend,len(records),'cumulative matched',flush=True)
        need(len(records)==274,'missing calls')
        with (out/'calls.csv').open('w',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=list(records[0]),lineterminator='\n')
            w.writeheader();w.writerows(records)
        counts={k:dict(Counter(str(x[k]) for x in records)) for k in ('build','outer','backend','checker','warm','rewrite','nonzero_high')}
        report=dict(calls=len(records),inputs=sum(x['m'] for x in records),engine_rows=sum(x['packed_rows'] for x in records),
                    words_per_snapshot=sum(x['words'] for x in records),public_ops=sum(x['public_ops'] for x in records),
                    counters=counts,runs_with_splits=sum(x['splits']>0 for x in records),max_rows=max(x['m'] for x in records),
                    solver_sha256=SOLVER,review_sha256=ARCHIVE,python=sys.version.split()[0])
        (out/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    need(len(sys.argv)==3 or sys.argv[3:]==['--tuples'],'review.zip out_dir [--tuples]')
    main(Path(sys.argv[1]),Path(sys.argv[2]),len(sys.argv)==4)
