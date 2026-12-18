import ctypes as ct,sysconfig,sys,subprocess,tempfile,time
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'engine'))
from adapter import Adapter,locklab,check_key
U=locklab.U
class Fast:
 def __init__(self,base):
    self.engine=base.engine
    with tempfile.TemporaryDirectory() as tmp:
        lib=Path(tmp)/'pack.so'
        subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC','-I'+sysconfig.get_paths()['include'],str(root/'pack.cpp'),'-o',str(lib)],check=True)
        self.fn=ct.PyDLL(str(lib)).pack_rows
        self.fn.argtypes=[ct.c_int,ct.py_object,ct.POINTER(U),ct.c_ssize_t]
        self.fn.restype=ct.c_int
 def pack(self,n,f):
    if type(n)!=int or not 1<=n<=256 or len(f)>100000:raise ValueError('Invalid size')
    if type(f)!=list:return locklab.pack(n,f)
    data=(U*(8*len(f)))()
    if self.fn(n,f,data,len(f)):raise ValueError('Invalid normalized clause')
    return data
 def solve(self,n,f):
    data=self.pack(n,f)
    report=(U*(4+len(locklab.FIELDS)))()
    res=self.engine.lib.locklab(n,locklab.MODES.index('unified'),len(f),data,report,None,0)
    if res not in (0,1):raise RuntimeError('Internal error')
    key=None
    if res:
        key=f"{sum(report[i] << (64*i) for i in range(4)):0{n}b}"[::-1]
        check_key(n,f,key)
    return dict(status='SAT' if res else 'UNSAT',key=key,**dict(zip(locklab.FIELDS,report[4:],strict=True)))
