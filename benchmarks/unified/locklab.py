"""LockLab-only 3-CNF prototype. Requires Python 3.12 and a C++17 compiler."""
import argparse
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HOME = Path(__file__).resolve().parent
MODES = ("restart", "retain", "local", "links", "unified")
FIELDS = ("nodes splits probes failed_trials common_units binary_clauses signed_links "
          "parity_equations initial_rank reductions algebra_units algebra_conflicts "
          "single_repairs block_repairs guarded_repairs proof_checks captured_keys "
          "separator_choices max_depth algebra_finished proof_splits flip_repairs "
          "overwrite_repairs").split()
U = ct.c_uint64


def read(path):
    """Read normalized DIMACS, preserving empty clauses and input order."""
    n = count = None
    clauses, row = [], []
    for line in Path(path).read_text(encoding="ascii").splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[:2] == ["p", "cnf"]:
            if n is not None or len(fields) != 4:
                raise ValueError("Expected one DIMACS header")
            n, count = map(int, fields[2:])
            continue
        if n is None:
            raise ValueError("Missing p cnf header")
        for token in fields:
            x = int(token)
            if x:
                row.append(x)
            else:
                clauses.append(tuple(row))
                row = []
    if n is None or row or count != len(clauses):
        raise ValueError("Missing header, clause terminator or wrong clause count")
    return n, clauses


def satisfies(f, key):
    return all(any((key[abs(x)-1] == "1") == (x > 0) for x in c) for c in f)


def pack(n, f):
    if type(n) is not int or not 1 <= n <= 128 or len(f) > 100000:
        raise ValueError("Require 1 to 128 dials and at most 100,000 clauses")
    words = []
    for row in f:
        support = bad = 0
        if len(row) > 3:
            raise ValueError("Clauses have width at most three")
        for literal in row:
            if type(literal) is not int or not 1 <= abs(literal) <= n:
                raise ValueError("Invalid dial")
            k = 1 << (abs(literal) - 1)
            if k & support:
                raise ValueError("A clause needs distinct dial IDs")
            support |= k
            if literal < 0:
                bad |= k
        if n > 64:
            words.extend((support & ((1 << 64)-1), support >> 64, bad & ((1 << 64)-1), bad >> 64))
        else:
            words.extend((support, bad))
    return (U * len(words))(*words)


class Solver:
    def __init__(self):
        self.build = TemporaryDirectory()
        self.libs = {False: self.compile(False)}

    def compile(self, wide):
        target = Path(self.build.name) / ("wide.so" if wide else "locklab.so")
        cmd = [os.environ.get("CXX", "c++"), "-std=c++17", "-O3", "-shared", "-fPIC",
               str(HOME / "locklab.cpp"), "-o", str(target)]
        if wide:
            cmd.insert(1, "-DWIDE")
        subprocess.run(cmd, check=True)
        lib = ct.CDLL(str(target))
        lib.locklab.argtypes = [ct.c_int, ct.c_int, ct.c_int, ct.POINTER(U),
                                    ct.POINTER(U), ct.POINTER(ct.c_char), ct.c_int]
        lib.locklab.restype = ct.c_int
        return lib

    def solve(self, n, f, mode="unified", trace=False):
        data = pack(n, f)
        if (n > 64) not in self.libs:
            self.libs[True] = self.compile(True)
        lib = self.libs[n > 64]
        report = (U * (2+len(FIELDS)))()
        buf = ct.create_string_buffer(32768) if trace else None
        res = lib.locklab(n, MODES.index(mode), len(f), data, report, buf,
                               len(buf) if trace else 0)
        if res not in (0, 1):
            raise RuntimeError("Invalid input or internal error")
        key = f"{(report[0] | (report[1]<<64)):0{n}b}"[::-1] if res == 1 else None
        if key is not None and not satisfies(f, key):
            raise RuntimeError("Rejected key")
        answer = dict(status="SAT" if res else "UNSAT", key=key,
                      work=dict(zip(FIELDS, report[2:], strict=True)))
        if trace:
            answer["trace"] = buf.value.decode().splitlines()
        return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--mode", choices=MODES, default="unified")
    parser.add_argument("--trace", action="store_true")
    opt = parser.parse_args()
    try:
        print(json.dumps(Solver().solve(*read(opt.file), mode=opt.mode, trace=opt.trace), indent=2))
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
