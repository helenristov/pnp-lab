import ctypes as ct,sysconfig,sys,subprocess,tempfile,time
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'engine'))
from adapter import Adapter,locklab,check_key
U=locklab.U


def _snapshot(n, f):
    """Detach every mutable container before packing. Copying is not atomic."""
    if type(n) is not int or not 1 <= n <= 256:
        raise ValueError('Invalid size')
    if type(f) is not list and type(f) is not tuple:
        raise ValueError('Expected a list or tuple of clauses')

    # One extra entry distinguishes overflow from a legal maximum.
    outer = f[:100001]
    if len(outer) > 100000:
        raise ValueError('Invalid size')
    rows = []
    for row in outer:
        if type(row) is not list and type(row) is not tuple:
            raise ValueError('Invalid normalized clause')
        frozen = tuple(row[:4])
        if len(frozen) > 3:
            raise ValueError('Invalid normalized clause')
        for literal in frozen:
            if type(literal) is not int:
                raise ValueError('Invalid normalized clause')
        rows.append(frozen)
    # pack_rows expects an exact list. Keep the tuple route on locklab.pack.
    return rows if type(f) is list else tuple(rows)


class Fast:
 def __init__(self,base):
    self.engine=base.engine
    with tempfile.TemporaryDirectory() as tmp:
        lib=Path(tmp)/'pack.so'
        subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC','-I'+sysconfig.get_paths()['include'],str(root/'pack.cpp'),'-o',str(lib)],check=True)
        self.fn=ct.PyDLL(str(lib)).pack_rows
        self.fn.argtypes=[ct.c_int,ct.py_object,ct.POINTER(U),ct.c_ssize_t]
        self.fn.restype=ct.c_int

 def _prepare(self, n, f):
    rows = _snapshot(n, f)
    count = len(rows)
    if type(rows) is list:
        data = (U * (8 * count))()
        if self.fn(n, rows, data, count):
            raise ValueError('Invalid normalized clause')
    else:
        data = locklab.pack(n, rows)
    return rows, count, data

 def pack(self, n, f):
    """Return the packed words for this call's private copy."""
    return self._prepare(n, f)[2]

 def solve(self, n, f):
    rows, count, data = self._prepare(n, f)
    report = (U * (4 + len(locklab.FIELDS)))()
    res = self.engine.lib.locklab(n, locklab.MODES.index('unified'),
                                  count, data, report, None, 0)
    if res not in (0, 1):
        raise RuntimeError('Internal error')
    key = None
    if res:
        key = f"{sum(report[i] << (64*i) for i in range(4)):0{n}b}"[::-1]
        check_key(n, rows, key)
    return dict(status='SAT' if res else 'UNSAT', key=key,
                **dict(zip(locklab.FIELDS, report[4:], strict=True)))
