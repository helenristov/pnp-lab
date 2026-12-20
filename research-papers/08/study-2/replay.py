"""Reproduce a comparison only on LockLab's fixed five-bit core / eight-bit blocks."""
import csv,hashlib,itertools as it,subprocess,sys,tempfile,zipfile
from pathlib import Path
from io import StringIO
HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'LockLab-Repair-Verification-Source.zip'
SHA = 'd3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0'
MODES = ('standard','inspected','first-only','pure-only','off')
FIELDS = ('nodes splits probes failed_trials common_units binary_clauses signed_links '
          'parity_equations single_repairs block_repairs guarded_repairs proof_checks '
          'proof_splits captured_keys separator_choices max_depth').split()

def holds(f,bits):
    return all(any((bits[abs(x)-1]=='1')==(x>0) for x in clause) for clause in f)

def family(k,sat):
    assert 1<=k<=31
    core=[tuple(sign*x for x in t) for t in it.combinations(range(1,6),3)
          for sign in (1,-1) if not (sat and sign==1 and t==(1,2,3))]
    assert [w for w in map(''.join,it.product('01',repeat=5)) if holds(core,w)]==(['00011'] if sat else [])
    rows=core+[(-6,4,5)]
    for j in range(k):
        rows.extend((6,-u,v) for u,v in it.permutations(range(7+8*j,15+8*j),2))
    n=8*k+6
    assert all(len(set(map(abs,c)))==len(c)==3 for c in rows)
    assert len(rows)==len({frozenset(c) for c in rows})==56*k+21-int(sat)
    assert {x for c in rows for x in c}==set(range(-n,n+1))-{0}
    connected={1}
    for c in rows:
        adjacent=set(map(abs,c))
        assert connected.intersection(adjacent)
        connected.update(adjacent)
    assert len(connected)==n
    if sat:
        assert holds(rows,'000110'+'0'*(8*k)) and holds(rows,'000111'+'01'*(4*k))
    return n,rows

def edit(path,mode):
    """Test controls in extracted temporary copies only."""
    t=path.read_text()
    def replace(a,b):
        nonlocal t
        assert t.count(a)==1
        t=t.replace(a,b)
    if mode=='off':
        replace('&& try_repair(s,r)','&& false && try_repair(s,r)')
    elif mode=='pure-only':
        replace('if(i<0) return false;', 'if(i<0 || best>0) return false;')
    elif mode=='first-only':
        replace('&& try_repair(s,r)','&& stats[SINGLE]+stats[BLOCK]+stats[GUARDED]==0 && try_repair(s,r)')
    elif mode=='inspected':
        # Throw on any pure bit at a main ranking or on an unexpected repair.
        replace('bool again=false;', '''for(int h=0; h<r.count; ++h) {
                int v=r.order[h];
                if(!r.vote[0][v] || !r.vote[1][v]) throw 1;
            }
            bool again=false;''')
        replace('if(!code || found) return false;', '''if(!code || found) return false;
        if(code!=1 || best==0) throw 2;
        if(stats[SINGLE]==0) {
            if(i!=5 || !val || stats[PROOFS]!=1) throw 3;
        } else if(stats[SINGLE]==1) {
            if(!((i<3 && !val && stats[PROOFS]==6) ||
                 (i>=3 && i<=4 && val && stats[PROOFS]==7))) throw 4;
        } else throw 5;''')
    else: raise ValueError(mode)
    path.write_text(t)

def worker(root,mode,out):
    sys.path.insert(0,str(root))
    from solvers.scc.unified_scc import UnifiedSCC
    from solvers.scc.native_scc import NativeSCC
    data=StringIO()
    w=csv.writer(data,lineterminator='\n')
    w.writerow(['solver','policy','gate','k','variables','clauses','status',*FIELDS,'key'])
    for Solver,cap in [(UnifiedSCC,128),(NativeSCC,256)]:
        for backend in (['cpp','python'] if mode=='standard' else ['cpp']):
            s=Solver(backend=backend)
            assert s.backend==backend
            limit=15 if mode in ('off','pure-only') else (cap-6)//8
            for k in range(1,limit+1):
                for sat in (False,True):
                    n,f=family(k,sat)
                    a=s.solve(n,f)
                    v=a.get('work',a)
                    assert 'two_sat' not in a and a['status']==('SAT' if sat else 'UNSAT')
                    if sat: assert len(a['key'])==n and holds(f,a['key'])
                    else: assert a['key'] is None
                    assert all(v[z]==0 for z in ('block_repairs','guarded_repairs','proof_splits',
                               'parity_equations','signed_links','binary_clauses','common_units','separator_choices'))
                    if mode in ('standard','inspected'):
                        target=(1,0,2,6 if sat else 7)
                    elif mode=='first-only':
                        target=(2 if sat else 3,1,1,1)
                    else:
                        target=(3,2,0,0) if sat else (4*2**k+3,2*2**k+1,0,0)
                    actual=tuple(v[x] for x in ('nodes','splits','single_repairs','proof_checks'))
                    assert actual==target,(Solver.__name__,backend,mode,k,sat,actual,target)
                    w.writerow([Solver.__name__,mode,backend,k,n,len(f),a['status'],*[v[q] for q in FIELDS],a['key']])
            print(mode,backend,Solver.__name__,'passed through k =',limit,flush=True)
    out.write_text(data.getvalue())

def run():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    cmd=[sys.executable,'-IBS']
    merged=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        with zipfile.ZipFile(SOURCE) as z: z.extractall(d/'build')
        subprocess.run([*cmd,str(d/'build/solvers/scc/build_backend.py')],check=True)
        ext,=list((d/'build/solvers/scc').glob('_certfast*.so'))
        for mode in MODES:
            root=d/mode
            with zipfile.ZipFile(SOURCE) as z: z.extractall(root)
            (root/'solvers/scc'/ext.name).write_bytes(ext.read_bytes())
            if mode!='standard':
                for rel in ('benchmarks/unified/locklab.cpp','solvers/engine/solver/locklab.cpp'):
                    edit(root/rel,mode)
            out=d/(mode+'.csv')
            subprocess.run([*cmd,str(Path(__file__).resolve()),'--worker',str(root),mode,str(out)],check=True)
            lines=out.read_text().splitlines()
            merged.extend(lines[1:] if merged else lines)
    data='\n'.join(merged)+'\n'
    rows=list(csv.DictReader(StringIO(data)))
    assert len(rows)==488
    idx={(r['solver'],r['policy'],r['gate'],r['k'],r['status']):tuple(r[q] for q in FIELDS+['key']) for r in rows}
    assert len(idx)==len(rows)
    for (s,m,g,k,a),v in idx.items():
        if m in ('standard','inspected'): assert v==idx[s,'standard','cpp',k,a]
        if m=='off': assert v==idx[s,'pure-only','cpp',k,a]
    expected=HERE/'results.csv'
    if expected.is_file():
        assert expected.read_text()==data,'Snapshot mismatch'
        print('Matched all',len(rows),'recorded decisions, counters and keys.')
    else:
        expected.write_text(data)
        print('Recorded',len(rows),'decisions.')
if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without -O.')
    if len(sys.argv)==5 and sys.argv[1]=='--worker':
        worker(Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
    else:
        assert len(sys.argv)==1
        run()
