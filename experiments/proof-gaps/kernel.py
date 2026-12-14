"""Choose portable Python or optional native P2. No exact search in either version."""
from ctypes import CDLL, POINTER, c_int, c_uint64, c_void_p
from pathlib import Path
import os
from weakref import finalize
from reference import Propagator
from instances import simplify

path = Path(__file__).with_name("fast.so")
LIB = None
if path.exists() and not os.environ.get("PURE_PYTHON"):
    LIB = CDLL(str(path))
    LIB.build.argtypes = [POINTER(c_int), c_int]
    LIB.build.restype = c_void_p
    LIB.release.argtypes = [c_void_p]
    LIB.release.restype = None
    LIB.probe.argtypes = [c_void_p, POINTER(c_int), c_int, POINTER(c_uint64)]
    LIB.probe.restype = c_int


def pivot(f, w):
    counts = {}
    for c in simplify(f, w):
        for x in c:
            counts[abs(x)] = counts.get(abs(x), 0) + 1
    return min(counts, key=lambda x: (-counts[x], x), default=0)


class Kernel:
    def __init__(self, f, native=True):
        self.f = f
        self.vs = sorted({abs(x) for c in f for x in c})
        self.calls = 0
        self.ptr = None
        if any(len(c) > 3 or len(c) != len({abs(x) for x in c})
               or any(type(t) is not int or not 1 <= abs(t) <= 64 for t in c) for c in f):
            raise ValueError("Use normalized clauses of width <= 3 on variables 1 to 64.")
        if LIB is not None and native:
            raw = [x for c in f for x in (*c, 0)]
            self.ptr = LIB.build((c_int * len(raw))(*raw), len(raw))
            self.finalizer = finalize(self, LIB.release, self.ptr)
        else:
            self.ref = Propagator(f)

    def call(self, a=(), need_block=True):
        """Return (pivot, closure). Pivot -1 means conflict and 0 means solved."""
        self.calls += 1
        if self.ptr is None:
            w = self.ref.close(a)
            return (-1, None) if w is None else (pivot(self.f, w), w)
        if any(type(x) is not int or not 1 <= abs(x) <= 64 for x in a):
            raise ValueError("Out-of-range assumption")
        out = (c_uint64 * 2)()
        v = LIB.probe(self.ptr, (c_int * len(a))(*a), len(a), out)
        if v < 0 or (not need_block and v > 0):
            return v, None
        p, q = out
        w = set()
        while p or q:
            bit = (p | q) & -(p | q)
            w.add(bit.bit_length() * (1 if (p & bit) else -1))
            p &= ~bit
            q &= ~bit
        return v, w
